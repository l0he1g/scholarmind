"""
知识合并模块

检测相似经验并合并
"""
import numpy as np
from typing import List, Tuple, Dict
from loguru import logger

from .models import ExperienceMergeCandidate, MergedExperience


class KnowledgeMerger:
    """
    知识合并器
    
    职责：
    1. 检测相似经验
    2. 评估合并可行性
    3. 执行合并
    """
    
    def __init__(self, config: Dict):
        self.config = config
        self.similarity_threshold = config.get('merge_similarity_threshold', 0.85)
        
    async def find_merge_candidates(
        self,
        experiences: List[Dict],
        embeddings: Dict[str, np.ndarray]
    ) -> List[ExperienceMergeCandidate]:
        """
        查找可合并的经验
        
        Args:
            experiences: 经验列表
            embeddings: 经验ID到嵌入向量的映射
            
        Returns:
            合并候选列表
        """
        candidates = []
        
        for i, exp1 in enumerate(experiences):
            for j, exp2 in enumerate(experiences):
                if i >= j:
                    continue
                    
                exp1_id = exp1.get('id')
                exp2_id = exp2.get('id')
                
                # 计算相似度
                similarity = self._calculate_similarity(
                    exp1, exp2,
                    embeddings.get(exp1_id),
                    embeddings.get(exp2_id)
                )
                
                if similarity >= self.similarity_threshold:
                    # 评估合并可行性
                    can_merge, conflicts = self._assess_merge_feasibility(exp1, exp2)
                    
                    candidate = ExperienceMergeCandidate(
                        source_id=exp1_id,
                        target_id=exp2_id,
                        similarity_score=similarity,
                        can_merge=can_merge,
                        merge_confidence=similarity if can_merge else similarity * 0.5,
                        merge_strategy=self._determine_merge_strategy(exp1, exp2),
                        conflicts=conflicts
                    )
                    candidates.append(candidate)
                    
        # 按相似度排序
        candidates.sort(key=lambda x: x.similarity_score, reverse=True)
        
        logger.info(f"Found {len(candidates)} merge candidates")
        return candidates
        
    def _calculate_similarity(
        self,
        exp1: Dict,
        exp2: Dict,
        emb1: np.ndarray = None,
        emb2: np.ndarray = None
    ) -> float:
        """计算经验相似度"""
        scores = []
        
        # 1. 类型相似度
        type1 = exp1.get('experience_type', '')
        type2 = exp2.get('experience_type', '')
        if type1 == type2:
            scores.append(1.0)
        else:
            scores.append(0.3)
            
        # 2. 内容相似度（基于关键词）
        content1 = exp1.get('content', {})
        content2 = exp2.get('content', {})
        
        # 提取文本进行比较
        text1 = self._extract_text(content1)
        text2 = self._extract_text(content2)
        
        text_sim = self._text_similarity(text1, text2)
        scores.append(text_sim)
        
        # 3. 向量相似度（如果可用）
        if emb1 is not None and emb2 is not None:
            vec_sim = self._cosine_similarity(emb1, emb2)
            scores.append(vec_sim)
            
        # 加权平均
        return sum(scores) / len(scores)
        
    def _extract_text(self, content: Dict) -> str:
        """从内容中提取文本"""
        texts = []
        
        # 提取常见字段
        for key in ['method_name', 'description', 'innovation', 
                   'approach', 'strategy', 'original_problem']:
            if key in content and content[key]:
                texts.append(str(content[key]))
                
        return ' '.join(texts).lower()
        
    def _text_similarity(self, text1: str, text2: str) -> float:
        """计算文本相似度（Jaccard）"""
        if not text1 or not text2:
            return 0.0
            
        # 分词
        words1 = set(text1.split())
        words2 = set(text2.split())
        
        if not words1 or not words2:
            return 0.0
            
        # Jaccard 相似度
        intersection = words1 & words2
        union = words1 | words2
        
        return len(intersection) / len(union)
        
    def _cosine_similarity(self, v1: np.ndarray, v2: np.ndarray) -> float:
        """计算余弦相似度"""
        norm1 = np.linalg.norm(v1)
        norm2 = np.linalg.norm(v2)
        
        if norm1 == 0 or norm2 == 0:
            return 0.0
            
        return np.dot(v1, v2) / (norm1 * norm2)
        
    def _assess_merge_feasibility(
        self,
        exp1: Dict,
        exp2: Dict
    ) -> Tuple[bool, List[str]]:
        """评估合并可行性"""
        conflicts = []
        
        content1 = exp1.get('content', {})
        content2 = exp2.get('content', {})
        
        # 检查关键字段冲突
        critical_fields = ['method_name', 'paradigm', 'approach']
        for field in critical_fields:
            val1 = content1.get(field)
            val2 = content2.get(field)
            
            if val1 and val2 and val1 != val2:
                # 值不同但不一定是冲突，需要进一步判断
                if self._is_contradictory(val1, val2):
                    conflicts.append(f"{field}: {val1} vs {val2}")
                    
        return len(conflicts) == 0, conflicts
        
    def _is_contradictory(self, val1, val2) -> bool:
        """判断两个值是否矛盾"""
        # 简单实现：字符串相似度低于阈值视为矛盾
        if isinstance(val1, str) and isinstance(val2, str):
            words1 = set(val1.lower().split())
            words2 = set(val2.lower().split())
            
            if not words1 or not words2:
                return False
                
            intersection = words1 & words2
            union = words1 | words2
            
            similarity = len(intersection) / len(union) if union else 0
            return similarity < 0.3
            
        return val1 != val2
        
    def _determine_merge_strategy(self, exp1: Dict, exp2: Dict) -> str:
        """确定合并策略"""
        type1 = exp1.get('experience_type', '')
        type2 = exp2.get('experience_type', '')
        
        if type1 == type2:
            return "unify_same_type"
        else:
            return "cross_type_enhance"
            
    async def merge_experiences(
        self,
        candidate: ExperienceMergeCandidate,
        exp1: Dict,
        exp2: Dict,
        llm_client = None
    ) -> MergedExperience:
        """
        合并两条经验
        
        Args:
            candidate: 合并候选
            exp1, exp2: 要合并的经验
            llm_client: 可选的LLM客户端用于智能合并
            
        Returns:
            合并后的经验
        """
        import uuid
        
        logger.info(f"Merging {candidate.source_id} into {candidate.target_id}")
        
        if llm_client:
            # 使用LLM智能合并
            merged_content = await self._llm_merge(exp1, exp2, llm_client)
        else:
            # 规则合并
            merged_content = self._rule_merge(exp1, exp2)
            
        # 计算继承的有效性
        effectiveness1 = exp1.get('effectiveness', 0.5)
        effectiveness2 = exp2.get('effectiveness', 0.5)
        inherited = max(effectiveness1, effectiveness2) * 0.9  # 合并略微降低
        
        merged = MergedExperience(
            merged_id=str(uuid.uuid4())[:8],
            source_ids=[candidate.source_id, candidate.target_id],
            merged_content=merged_content,
            merged_by="knowledge_merger",
            inherited_effectiveness=inherited
        )
        
        logger.info(f"Created merged experience {merged.merged_id}")
        return merged
        
    def _rule_merge(self, exp1: Dict, exp2: Dict) -> Dict:
        """基于规则的合并"""
        content1 = exp1.get('content', {})
        content2 = exp2.get('content', {})
        
        merged = {}
        
        # 合并所有字段
        all_keys = set(content1.keys()) | set(content2.keys())
        
        for key in all_keys:
            val1 = content1.get(key)
            val2 = content2.get(key)
            
            if val1 == val2:
                merged[key] = val1
            elif val1 and val2:
                # 值不同，取更详细的那个
                if isinstance(val1, str) and isinstance(val2, str):
                    merged[key] = val1 if len(val1) > len(val2) else val2
                elif isinstance(val1, list) and isinstance(val2, list):
                    merged[key] = list(set(val1 + val2))  # 合并列表
                else:
                    merged[key] = val1  # 默认取第一个
            else:
                merged[key] = val1 or val2
                
        # 添加合并标记
        merged['_merged_from'] = [exp1.get('id'), exp2.get('id')]
        
        return merged
        
    async def _llm_merge(self, exp1: Dict, exp2: Dict, llm_client) -> Dict:
        """使用LLM智能合并"""
        # 构建提示
        prompt = f"""Merge the following two research experiences into a unified, more comprehensive experience.

Experience 1:
{exp1}

Experience 2:
{exp2}

Please create a merged version that:
1. Preserves all unique insights from both experiences
2. Resolves any contradictions intelligently
3. Organizes the content logically
4. Adds a synthesis of how these two approaches complement each other

Return the merged experience in the same JSON format."""

        try:
            response = await llm_client.generate(prompt)
            
            # 解析JSON
            import json
            import re
            json_match = re.search(r'```(?:json)?\s*({.*?})\s*```', response, re.DOTALL)
            if json_match:
                return json.loads(json_match.group(1))
            else:
                return json.loads(response.strip())
                
        except Exception as e:
            logger.error(f"LLM merge failed: {e}, falling back to rule merge")
            return self._rule_merge(exp1, exp2)
