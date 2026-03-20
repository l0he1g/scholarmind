"""
经验检索引擎

基于向量检索 + 关键词检索的混合搜索引擎
无需依赖知识图谱，使用轻量级方案
"""
import json
import numpy as np
from pathlib import Path
from typing import List, Dict, Any, Optional, Tuple
from datetime import datetime
import pickle
from dataclasses import dataclass

from loguru import logger

# 尝试导入向量数据库，如果不可用则使用本地方案
try:
    import faiss
    FAISS_AVAILABLE = True
except ImportError:
    FAISS_AVAILABLE = False
    logger.warning("FAISS not available, using numpy-based similarity search")

try:
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.metrics.pairwise import cosine_similarity
    SKLEARN_AVAILABLE = True
except ImportError:
    SKLEARN_AVAILABLE = False

from core.extractor.models import (
    ResearchExperience,
    ExtractedExperiences,
    ExperienceType
)


@dataclass
class SearchResult:
    """搜索结果"""
    experience_id: str
    experience_type: ExperienceType
    content: Any
    score: float
    source_paper_id: str
    source_paper_title: str
    

def cosine_similarity_numpy(a: np.ndarray, b: np.ndarray) -> float:
    """
    计算余弦相似度（纯numpy实现）
    
    Args:
        a: 向量a
        b: 向量b
        
    Returns:
        相似度分数
    """
    dot_product = np.dot(a, b)
    norm_a = np.linalg.norm(a)
    norm_b = np.linalg.norm(b)
    
    if norm_a == 0 or norm_b == 0:
        return 0.0
        
    return dot_product / (norm_a * norm_b)


class EmbeddingGenerator:
    """
    向量嵌入生成器
    
    支持多种嵌入方式：
    1. OpenAI API
    2. 本地模型（sentence-transformers）
    3. TF-IDF（无外部依赖）
    """
    
    def __init__(self, config: dict):
        self.config = config
        self.provider = config.get('provider', 'openai')
        self.model = config.get('model', 'text-embedding-3-small')
        self.dimension = config.get('dimension', 1536)
        
        self._init_client()
        
    def _init_client(self):
        """初始化嵌入客户端"""
        if self.provider == 'openai':
            import openai
            api_key = self.config.get('api_key')
            if not api_key:
                logger.warning("API key not found, falling back to TF-IDF")
                self.provider = 'tfidf'
                self.dimension = 512  # TF-IDF 默认维度
            else:
                # 支持自定义 base_url（如硅基流动）
                base_url = self.config.get('base_url')
                if base_url:
                    self.client = openai.OpenAI(
                        api_key=api_key,
                        base_url=base_url
                    )
                    logger.info(f"Using custom OpenAI-compatible endpoint: {base_url}")
                else:
                    self.client = openai.OpenAI(api_key=api_key)
                
        elif self.provider == 'local':
            try:
                from sentence_transformers import SentenceTransformer
                self.model = SentenceTransformer(self.config.get('model', 'all-MiniLM-L6-v2'))
                self.dimension = 384  # MiniLM 默认维度
            except ImportError:
                logger.warning("sentence-transformers not available, falling back to TF-IDF")
                self.provider = 'tfidf'
                
        if self.provider == 'tfidf':
            self.vectorizer = TfidfVectorizer(
                max_features=self.dimension,
                stop_words='english'
            )
            self._is_fitted = False
            
    async def generate(self, text: str) -> List[float]:
        """
        生成文本的向量嵌入

        Args:
            text: 输入文本

        Returns:
            向量嵌入
        """
        if self.provider == 'openai':
            try:
                # 使用同步调用（OpenAI SDK 默认是同步的）
                import asyncio
                loop = asyncio.get_event_loop()
                response = await loop.run_in_executor(
                    None,
                    lambda: self.client.embeddings.create(
                        model=self.model,
                        input=text[:8000]
                    )
                )
                return response.data[0].embedding
            except Exception as e:
                logger.error(f"Embedding generation failed: {e}")
                return self._fallback_embedding(text)
                
        elif self.provider == 'local':
            try:
                embedding = self.model.encode(text)
                return embedding.tolist()
            except Exception as e:
                logger.error(f"Local embedding failed: {e}")
                return self._fallback_embedding(text)
                
        else:  # tfidf
            return self._fallback_embedding(text)
            
    def _fallback_embedding(self, text: str) -> List[float]:
        """
        回退嵌入方案（简单的哈希特征）
        
        将文本转换为固定维度的向量
        """
        # 使用简单的词频哈希作为回退
        vector = np.zeros(self.dimension)
        words = text.lower().split()
        
        for i, word in enumerate(words[:100]):  # 限制前100个词
            hash_val = hash(word) % self.dimension
            vector[hash_val] += 1
            
        # 归一化
        norm = np.linalg.norm(vector)
        if norm > 0:
            vector = vector / norm
            
        return vector.tolist()
        
    def generate_batch(self, texts: List[str]) -> List[List[float]]:
        """
        批量生成嵌入
        
        Args:
            texts: 文本列表
            
        Returns:
            向量列表
        """
        if self.provider == 'openai':
            try:
                # 截断文本
                truncated = [t[:8000] for t in texts]
                response = self.client.embeddings.create(
                    model=self.model,
                    input=truncated
                )
                return [item.embedding for item in response.data]
            except Exception as e:
                logger.error(f"Batch embedding failed: {e}")
                
        # 逐个生成
        import asyncio
        return [asyncio.run(self.generate(t)) for t in texts]


class ExperienceIndex:
    """
    经验索引
    
    使用 FAISS 或 numpy 实现高效的向量检索
    """
    
    def __init__(self, config: dict, storage_dir: Path):
        self.config = config
        self.storage_dir = storage_dir
        self.dimension = config.get('dimension', 1536)
        
        # 经验数据
        self.experiences: Dict[str, Dict] = {}
        self.embeddings: Dict[str, np.ndarray] = {}
        
        # 向量索引
        self.faiss_index = None
        self.id_to_key: Dict[int, str] = {}
        
        # 关键词索引（倒排索引）
        self.inverted_index: Dict[str, List[str]] = {}
        
        # 加载已有数据
        self._load()
        
    def _load(self):
        """加载已有索引"""
        index_file = self.storage_dir / 'experience_index.pkl'
        if index_file.exists():
            try:
                with open(index_file, 'rb') as f:
                    data = pickle.load(f)
                    self.experiences = data.get('experiences', {})
                    self.embeddings = data.get('embeddings', {})
                    self.inverted_index = data.get('inverted_index', {})
                    self._build_faiss_index()
                logger.info(f"Loaded {len(self.experiences)} experiences from index")
            except Exception as e:
                logger.warning(f"Failed to load index: {e}")
                
    def _build_faiss_index(self):
        """构建 FAISS 索引"""
        if not FAISS_AVAILABLE or not self.embeddings:
            return
            
        embeddings_list = list(self.embeddings.values())
        if not embeddings_list:
            return
            
        embeddings_array = np.array(embeddings_list).astype('float32')
        
        # 创建 FAISS 索引
        self.faiss_index = faiss.IndexFlatIP(self.dimension)  # 内积 = 余弦相似度（归一化后）
        self.faiss_index.add(embeddings_array)
        
        # 构建 ID 映射
        self.id_to_key = {i: k for i, k in enumerate(self.embeddings.keys())}
        
    def save(self):
        """保存索引"""
        index_file = self.storage_dir / 'experience_index.pkl'
        try:
            data = {
                'experiences': self.experiences,
                'embeddings': self.embeddings,
                'inverted_index': self.inverted_index,
                'updated_at': datetime.now().isoformat()
            }
            with open(index_file, 'wb') as f:
                pickle.dump(data, f)
            logger.info(f"Saved {len(self.experiences)} experiences to index")
        except Exception as e:
            logger.error(f"Failed to save index: {e}")
            
    def add_experience(self, experience_id: str, experience: Dict, embedding: List[float]):
        """
        添加经验到索引
        
        Args:
            experience_id: 经验ID
            experience: 经验数据
            embedding: 向量嵌入
        """
        # 添加向量
        self.experiences[experience_id] = experience
        self.embeddings[experience_id] = np.array(embedding)
        
        # 更新关键词索引
        text = self._extract_searchable_text(experience)
        words = self._tokenize(text)
        for word in words:
            if word not in self.inverted_index:
                self.inverted_index[word] = []
            if experience_id not in self.inverted_index[word]:
                self.inverted_index[word].append(experience_id)
                
        # 重建 FAISS 索引
        self._build_faiss_index()
        
    def _extract_searchable_text(self, experience: Dict) -> str:
        """提取可搜索的文本内容"""
        texts = []
        
        # 根据经验类型提取不同字段
        exp_type = experience.get('type', '')
        content = experience.get('content', {})
        
        if exp_type == 'methodology':
            texts.extend([
                content.get('method_name', ''),
                content.get('description', ''),
                content.get('innovation', ''),
                ' '.join(content.get('applicable_domains', [])),
                ' '.join(content.get('applicable_problem_types', []))
            ])
        elif exp_type == 'problem_decomposition':
            texts.extend([
                content.get('original_problem', ''),
                content.get('decomposition_strategy', ''),
                content.get('decomposition_logic', '')
            ])
        elif exp_type == 'experiment_design':
            texts.extend([
                ' '.join(content.get('objectives', [])),
                ' '.join(content.get('datasets', [])),
                content.get('dataset_selection_reason', '')
            ])
            
        return ' '.join(texts)
        
    def _tokenize(self, text: str) -> List[str]:
        """分词"""
        # 简单分词：小写、去标点、按空格分割
        import re
        text = re.sub(r'[^\w\s]', ' ', text.lower())
        words = text.split()
        # 过滤停用词（简单列表）
        stopwords = {'the', 'a', 'an', 'is', 'are', 'was', 'were', 'be', 'been',
                    'have', 'has', 'had', 'do', 'does', 'did', 'will', 'would',
                    'could', 'should', 'may', 'might', 'must', 'shall', 'can',
                    'need', 'dare', 'ought', 'used', 'to', 'of', 'in', 'for',
                    'on', 'with', 'at', 'by', 'from', 'as', 'into', 'through',
                    'during', 'before', 'after', 'above', 'below', 'between',
                    'and', 'but', 'or', 'yet', 'so', 'if', 'because', 'although',
                    'though', 'while', 'where', 'when', 'that', 'which', 'who',
                    'whom', 'whose', 'what', 'this', 'these', 'those', 'i', 'me',
                    'my', 'myself', 'we', 'our', 'ours', 'ourselves', 'you', 'your',
                    'yours', 'yourself', 'yourselves', 'he', 'him', 'his', 'himself',
                    'she', 'her', 'hers', 'herself', 'it', 'its', 'itself', 'they',
                    'them', 'their', 'theirs', 'themselves', 'what', 'which', 'who',
                    'whom', 'this', 'that', 'these', 'those', 'am', 'is', 'are',
                    'was', 'were', 'be', 'been', 'being'}
        return [w for w in words if w not in stopwords and len(w) > 2]
        
    def vector_search(self, query_embedding: List[float], top_k: int = 10) -> List[Tuple[str, float]]:
        """
        向量相似度搜索
        
        Args:
            query_embedding: 查询向量
            top_k: 返回结果数
            
        Returns:
            [(experience_id, score), ...]
        """
        if not self.embeddings:
            return []
            
        query_array = np.array(query_embedding).astype('float32')
        
        # 使用 FAISS（如果可用）
        if FAISS_AVAILABLE and self.faiss_index is not None:
            scores, indices = self.faiss_index.search(
                query_array.reshape(1, -1), 
                min(top_k, len(self.embeddings))
            )
            results = []
            for idx, score in zip(indices[0], scores[0]):
                if idx != -1 and idx in self.id_to_key:
                    results.append((self.id_to_key[idx], float(score)))
            return results
        else:
            # 使用 numpy 暴力搜索
            query_norm = query_array / np.linalg.norm(query_array)
            scores = []
            
            for exp_id, emb in self.embeddings.items():
                emb_norm = emb / np.linalg.norm(emb)
                similarity = np.dot(query_norm, emb_norm)
                scores.append((exp_id, float(similarity)))
                
            # 排序并返回 top_k
            scores.sort(key=lambda x: x[1], reverse=True)
            return scores[:top_k]
            
    def keyword_search(self, keywords: List[str], top_k: int = 10) -> List[Tuple[str, float]]:
        """
        关键词搜索（基于倒排索引）
        
        Args:
            keywords: 关键词列表
            top_k: 返回结果数
            
        Returns:
            [(experience_id, score), ...]
        """
        if not self.inverted_index:
            return []
            
        # 统计每个经验匹配的查询词数量
        scores: Dict[str, int] = {}
        
        for keyword in keywords:
            keyword_lower = keyword.lower()
            if keyword_lower in self.inverted_index:
                for exp_id in self.inverted_index[keyword_lower]:
                    scores[exp_id] = scores.get(exp_id, 0) + 1
                    
        # 归一化分数
        max_score = max(scores.values()) if scores else 1
        normalized_scores = [
            (exp_id, score / max_score) 
            for exp_id, score in scores.items()
        ]
        
        # 排序并返回
        normalized_scores.sort(key=lambda x: x[1], reverse=True)
        return normalized_scores[:top_k]


class ExperienceSearchEngine:
    """
    经验搜索引擎
    
    支持：
    1. 向量语义搜索
    2. 关键词搜索
    3. 混合搜索（加权组合）
    """
    
    def __init__(self, config: dict):
        self.config = config
        self.storage_dir = Path('data/search')
        self.storage_dir.mkdir(parents=True, exist_ok=True)

        # 初始化组件
        self.embedding_generator = EmbeddingGenerator(config.get('embedding', {}))

        # 使用 embedding_generator 的实际维度更新索引配置
        index_config = config.copy()
        index_config['dimension'] = self.embedding_generator.dimension
        self.index = ExperienceIndex(index_config, self.storage_dir)

        # 搜索权重
        self.vector_weight = config.get('vector_weight', 0.7)
        self.keyword_weight = config.get('keyword_weight', 0.3)
        
    async def index_experiences(self, experiences: ExtractedExperiences):
        """
        将抽取的经验添加到搜索引擎
        
        Args:
            experiences: 经验集合
        """
        paper_id = experiences.paper_id
        
        # 索引各类经验
        tasks = []
        
        if experiences.methodology:
            tasks.append(self._index_single_experience(
                f"{paper_id}_method", 
                'methodology',
                experiences.methodology.model_dump(),
                experiences.paper_title
            ))
            
        if experiences.problem_decomposition:
            tasks.append(self._index_single_experience(
                f"{paper_id}_problem",
                'problem_decomposition',
                experiences.problem_decomposition.model_dump(),
                experiences.paper_title
            ))
            
        if experiences.experiment_design:
            tasks.append(self._index_single_experience(
                f"{paper_id}_exp",
                'experiment_design',
                experiences.experiment_design.model_dump(),
                experiences.paper_title
            ))
            
        for i, failure in enumerate(experiences.failures):
            tasks.append(self._index_single_experience(
                f"{paper_id}_failure_{i}",
                'failure_experience',
                failure.model_dump(),
                experiences.paper_title
            ))
            
        if experiences.domain_knowledge:
            tasks.append(self._index_single_experience(
                f"{paper_id}_domain",
                'domain_knowledge',
                experiences.domain_knowledge.model_dump(),
                experiences.paper_title
            ))
            
        for i, pattern in enumerate(experiences.reasoning_patterns):
            tasks.append(self._index_single_experience(
                f"{paper_id}_pattern_{i}",
                'reasoning_pattern',
                pattern.model_dump(),
                experiences.paper_title
            ))
            
        # 并发执行
        import asyncio
        await asyncio.gather(*tasks)
        
        # 保存索引
        self.index.save()
        
    async def _index_single_experience(
        self, 
        exp_id: str, 
        exp_type: str, 
        content: Dict,
        paper_title: str
    ):
        """索引单条经验"""
        # 生成可搜索文本
        text = self._experience_to_text(exp_type, content)
        
        # 生成向量嵌入
        embedding = await self.embedding_generator.generate(text)
        
        # 添加到索引
        self.index.add_experience(
            exp_id,
            {
                'type': exp_type,
                'content': content,
                'paper_title': paper_title
            },
            embedding
        )
        
    def _experience_to_text(self, exp_type: str, content: Dict) -> str:
        """将经验转换为可搜索文本"""
        texts = []
        
        if exp_type == 'methodology':
            texts = [
                content.get('method_name', ''),
                content.get('description', ''),
                content.get('innovation', ''),
                ' '.join(content.get('applicable_domains', [])),
                ' '.join(content.get('applicable_problem_types', []))
            ]
        elif exp_type == 'problem_decomposition':
            texts = [
                content.get('original_problem', ''),
                content.get('decomposition_strategy', ''),
                content.get('decomposition_logic', '')
            ]
            for sp in content.get('sub_problems', []):
                texts.append(sp.get('description', ''))
        elif exp_type == 'experiment_design':
            texts = [
                ' '.join(content.get('objectives', [])),
                ' '.join(content.get('datasets', [])),
                content.get('dataset_selection_reason', '')
            ]
            for m in content.get('metrics', []):
                texts.append(m.get('name', ''))
                texts.append(m.get('why_chosen', ''))
        elif exp_type == 'failure_experience':
            texts = [
                content.get('attempted_approach', ''),
                content.get('why_failed', ''),
                content.get('lessons_learned', '')
            ]
        elif exp_type == 'domain_knowledge':
            texts = [
                content.get('domain', ''),
                ' '.join(content.get('key_theorems', [])),
                ' '.join(content.get('common_tools', [])),
                ' '.join(content.get('best_practices', []))
            ]
            for c in content.get('key_concepts', []):
                texts.append(c.get('concept', ''))
                texts.append(c.get('definition', ''))
        elif exp_type == 'reasoning_pattern':
            texts = [
                content.get('pattern_name', ''),
                content.get('context', '')
            ]
            for step in content.get('steps', []):
                texts.append(step.get('description', ''))
                texts.append(step.get('rationale', ''))
                
        return ' '.join(filter(None, texts))
        
    async def search(
        self, 
        query: str, 
        top_k: int = 10,
        exp_types: Optional[List[str]] = None
    ) -> List[SearchResult]:
        """
        混合搜索
        
        Args:
            query: 查询文本
            top_k: 返回结果数
            exp_types: 经验类型过滤
            
        Returns:
            搜索结果列表
        """
        # 生成查询向量
        query_embedding = await self.embedding_generator.generate(query)
        
        # 提取查询关键词
        keywords = self.index._tokenize(query)
        
        # 向量搜索
        vector_results = self.index.vector_search(query_embedding, top_k * 2)
        
        # 关键词搜索
        keyword_results = self.index.keyword_search(keywords, top_k * 2)
        
        # 合并结果
        combined_scores: Dict[str, float] = {}
        
        # 添加向量搜索结果
        for exp_id, score in vector_results:
            combined_scores[exp_id] = self.vector_weight * score
            
        # 添加关键词搜索结果
        for exp_id, score in keyword_results:
            if exp_id in combined_scores:
                combined_scores[exp_id] += self.keyword_weight * score
            else:
                combined_scores[exp_id] = self.keyword_weight * score
                
        # 排序
        sorted_results = sorted(
            combined_scores.items(), 
            key=lambda x: x[1], 
            reverse=True
        )[:top_k]
        
        # 构建结果对象
        results = []
        for exp_id, score in sorted_results:
            if exp_id in self.index.experiences:
                exp_data = self.index.experiences[exp_id]
                
                # 类型过滤
                if exp_types and exp_data.get('type') not in exp_types:
                    continue
                    
                results.append(SearchResult(
                    experience_id=exp_id,
                    experience_type=ExperienceType(exp_data.get('type', 'domain_knowledge')),
                    content=exp_data.get('content'),
                    score=score,
                    source_paper_id=exp_id.split('_')[0],
                    source_paper_title=exp_data.get('paper_title', 'Unknown')
                ))
                
        return results
        
    def get_stats(self) -> Dict:
        """获取搜索引擎统计信息"""
        return {
            'total_experiences': len(self.index.experiences),
            'index_size_mb': (self.storage_dir / 'experience_index.pkl').stat().st_size / (1024 * 1024)
            if (self.storage_dir / 'experience_index.pkl').exists() else 0,
            'vector_dimension': self.index.dimension,
            'faiss_available': FAISS_AVAILABLE
        }
