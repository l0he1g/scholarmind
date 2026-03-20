"""
经验抽取管理器

统一管理经验抽取流程，包括：
- 批量处理论文
- 经验持久化
- 向量嵌入生成
- 质量评估
"""
import json
import asyncio
from pathlib import Path
from typing import List, Optional, Dict, Any
from datetime import datetime

from loguru import logger

from .llm_extractor import LLMExtractor
from .models import ExtractedExperiences, ResearchExperience, ExperienceType


class ExtractionManager:
    """
    经验抽取管理器
    
    功能：
    1. 批量抽取论文经验
    2. 经验持久化存储
    3. 生成向量嵌入（用于相似度检索）
    4. 质量评估与过滤
    """
    
    def __init__(self, config: dict):
        self.config = config
        self.extractor = LLMExtractor(config)
        
        # 存储配置
        self.storage_dir = Path('data/experiences')
        self.storage_dir.mkdir(parents=True, exist_ok=True)
        
        # 加载已有的经验ID
        self._experience_ids: set = set()
        self._load_existing_ids()
        
    def _load_existing_ids(self):
        """加载已存在的经验ID"""
        if self.storage_dir.exists():
            for file in self.storage_dir.glob('*.json'):
                self._experience_ids.add(file.stem)
        logger.info(f"Loaded {len(self._experience_ids)} existing experiences")
        
    async def extract_from_paper(
        self, 
        paper_content: Dict[str, str],
        save: bool = True
    ) -> ExtractedExperiences:
        """
        从单篇论文抽取经验
        
        Args:
            paper_content: 论文内容
            save: 是否保存到磁盘
            
        Returns:
            抽取的经验
        """
        paper_id = paper_content.get('paper_id', 'unknown')
        
        # 检查是否已抽取
        if paper_id in self._experience_ids:
            logger.info(f"Experiences for {paper_id} already extracted, loading...")
            return await self._load_experiences(paper_id)
            
        # 执行抽取
        experiences = await self.extractor.extract(paper_content)
        
        # 保存
        if save:
            await self._save_experiences(experiences)
            self._experience_ids.add(paper_id)
            
        return experiences
        
    async def extract_batch(
        self,
        papers: List[Dict[str, str]],
        max_concurrent: int = 3
    ) -> List[ExtractedExperiences]:
        """
        批量抽取论文经验
        
        Args:
            papers: 论文内容列表
            max_concurrent: 最大并发数
            
        Returns:
            抽取的经验列表
        """
        logger.info(f"Starting batch extraction for {len(papers)} papers")
        
        semaphore = asyncio.Semaphore(max_concurrent)
        
        async def extract_with_limit(paper):
            async with semaphore:
                try:
                    return await self.extract_from_paper(paper)
                except Exception as e:
                    logger.error(f"Failed to extract from {paper.get('paper_id')}: {e}")
                    return None
                    
        # 并发执行
        tasks = [extract_with_limit(paper) for paper in papers]
        results = await asyncio.gather(*tasks)
        
        # 过滤失败项
        successful = [r for r in results if r is not None]
        logger.info(f"Batch extraction complete: {len(successful)}/{len(papers)} successful")
        
        return successful
        
    async def _save_experiences(self, experiences: ExtractedExperiences):
        """
        保存经验到磁盘

        Args:
            experiences: 经验对象
        """
        file_path = self.storage_dir / f"{experiences.paper_id}.json"

        try:
            # 使用 Pydantic 的 model_dump(mode='json') 处理 datetime 序列化
            data = experiences.model_dump(mode='json')

            with open(file_path, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            logger.info(f"Saved experiences for {experiences.paper_id}")
        except PermissionError as e:
            logger.error(f"Permission denied when saving experiences for {experiences.paper_id}: {e}")
            raise
        except OSError as e:
            logger.error(f"OS error when saving experiences for {experiences.paper_id}: {e}")
            raise
        except Exception as e:
            logger.error(f"Failed to save experiences for {experiences.paper_id}: {e}")
            raise
            
    async def _load_experiences(self, paper_id: str) -> ExtractedExperiences:
        """
        从磁盘加载经验

        Args:
            paper_id: 论文ID

        Returns:
            经验对象
        """
        from pydantic import ValidationError

        file_path = self.storage_dir / f"{paper_id}.json"

        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            return ExtractedExperiences(**data)
        except FileNotFoundError:
            logger.error(f"Experience file not found: {file_path}")
            raise
        except json.JSONDecodeError as e:
            logger.error(f"Invalid JSON in experience file {paper_id}: {e}")
            raise
        except ValidationError as e:
            logger.error(f"Invalid experience data structure for {paper_id}: {e}")
            raise
        except Exception as e:
            logger.error(f"Failed to load experiences for {paper_id}: {e}")
            raise
        
    def get_experience_stats(self) -> Dict[str, Any]:
        """
        获取经验统计信息
        
        Returns:
            统计信息字典
        """
        stats = {
            'total_papers': len(self._experience_ids),
            'total_methodologies': 0,
            'total_problem_decompositions': 0,
            'total_experiment_designs': 0,
            'total_failures': 0,
            'total_domain_knowledges': 0,
            'total_reasoning_patterns': 0
        }
        
        for exp_file in self.storage_dir.glob('*.json'):
            try:
                with open(exp_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    
                if data.get('methodology'):
                    stats['total_methodologies'] += 1
                if data.get('problem_decomposition'):
                    stats['total_problem_decompositions'] += 1
                if data.get('experiment_design'):
                    stats['total_experiment_designs'] += 1
                if data.get('failures'):
                    stats['total_failures'] += len(data['failures'])
                if data.get('domain_knowledge'):
                    stats['total_domain_knowledges'] += 1
                if data.get('reasoning_patterns'):
                    stats['total_reasoning_patterns'] += len(data['reasoning_patterns'])
                    
            except Exception as e:
                logger.warning(f"Failed to load {exp_file}: {e}")
                
        return stats
