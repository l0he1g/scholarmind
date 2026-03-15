"""
论文采集管理器

统一管理多个数据源的采集，提供统一接口
"""
import asyncio
from typing import List, Dict, Set
from datetime import datetime
import json
import os
from pathlib import Path

from loguru import logger

from .models import PaperMetadata, ResearchQuery, HarvestResult, PaperSource
from .arxiv_source import ArxivHarvester
from .semantic_scholar_source import SemanticScholarHarvester


class HarvestManager:
    """
    论文采集管理器
    
    功能：
    1. 管理多个采集源
    2. 去重与合并
    3. 质量过滤
    4. 持久化存储
    5. 增量更新
    """
    
    def __init__(self, config: dict):
        self.config = config
        self.harvesters: Dict[PaperSource, object] = {}
        self._init_harvesters()
        
        # 元数据存储
        self.storage_dir = Path(config.get('storage', {}).get('papers_dir', 'data/papers'))
        self.metadata_file = Path(config.get('storage', {}).get('metadata_db', 'data/papers/metadata.json'))
        self._init_storage()
        
        # 已采集论文ID集合（用于去重）
        self._harvested_ids: Set[str] = set()
        self._load_existing_metadata()
        
    def _init_harvesters(self):
        """初始化采集器"""
        # arXiv
        arxiv_config = self.config.get('arxiv', {})
        if arxiv_config.get('enabled', True):
            self.harvesters[PaperSource.ARXIV] = ArxivHarvester(arxiv_config)
            
        # Semantic Scholar
        s2_config = self.config.get('semantic_scholar', {})
        if s2_config.get('enabled', True):
            self.harvesters[PaperSource.SEMANTIC_SCHOLAR] = SemanticScholarHarvester(s2_config)
            
    def _init_storage(self):
        """初始化存储目录"""
        self.storage_dir.mkdir(parents=True, exist_ok=True)
        self.metadata_file.parent.mkdir(parents=True, exist_ok=True)
        
    def _load_existing_metadata(self):
        """加载已存在的元数据"""
        if self.metadata_file.exists():
            try:
                with open(self.metadata_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    for paper_id in data.keys():
                        self._harvested_ids.add(paper_id)
                logger.info(f"Loaded {len(self._harvested_ids)} existing paper IDs")
            except Exception as e:
                logger.warning(f"Failed to load existing metadata: {e}")
                
    def _deduplicate_papers(self, papers: List[PaperMetadata]) -> List[PaperMetadata]:
        """
        论文去重
        
        去重策略：
        1. 检查 paper_id 是否已存在
        2. 检查标题+第一作者的相似度
        """
        unique_papers = []
        seen_titles: Dict[str, str] = {}  # title -> paper_id
        
        for paper in papers:
            # 检查 ID 是否已存在
            if paper.paper_id in self._harvested_ids:
                continue
                
            # 检查标题相似度（简化版）
            title_key = paper.title.lower().strip()
            if title_key in seen_titles:
                logger.debug(f"Duplicate title found: {paper.title}")
                continue
                
            unique_papers.append(paper)
            seen_titles[title_key] = paper.paper_id
            
        return unique_papers
        
    def _apply_quality_filter(self, papers: List[PaperMetadata]) -> List[PaperMetadata]:
        """
        应用质量过滤
        
        过滤条件：
        1. 引用数阈值
        2. 发表年份
        3. 质量评分
        """
        quality_config = self.config.get('quality_filter', {})
        min_citations = quality_config.get('min_citation_count', 0)
        min_year = quality_config.get('min_year', 2000)
        
        filtered = []
        for paper in papers:
            # 检查引用数
            if paper.citation_count < min_citations:
                continue
                
            # 检查年份
            if paper.published_date and paper.published_date.year < min_year:
                continue
                
            filtered.append(paper)
            
        return filtered
        
    def _merge_papers(self, papers_list: List[List[PaperMetadata]]) -> List[PaperMetadata]:
        """
        合并来自不同数据源的论文
        
        合并策略：
        1. 基于标题相似度识别同一论文
        2. 合并元数据（取最完整的）
        3. 累加引用数
        """
        # 简化的合并：先按ID去重，再返回
        all_papers = []
        for papers in papers_list:
            all_papers.extend(papers)
            
        # 按 ID 去重
        seen_ids = set()
        merged = []
        for paper in all_papers:
            if paper.paper_id not in seen_ids:
                merged.append(paper)
                seen_ids.add(paper.paper_id)
                
        return merged
        
    async def harvest(self, query: ResearchQuery) -> HarvestResult:
        """
        执行采集任务
        
        Args:
            query: 研究查询条件
            
        Returns:
            采集结果
        """
        logger.info(f"Starting harvest with query: {query.keywords}")
        
        all_papers = []
        source_distribution = {}
        
        # 并发从多个源采集
        async with asyncio.TaskGroup() as tg:
            tasks = {}
            for source, harvester in self.harvesters.items():
                task = tg.create_task(
                    self._harvest_from_source(harvester, query)
                )
                tasks[source] = task
                
        # 收集结果
        for source, task in tasks.items():
            papers = task.result()
            all_papers.append(papers)
            source_distribution[source.value] = len(papers)
            
        # 合并
        merged_papers = self._merge_papers(all_papers)
        
        # 去重
        unique_papers = self._deduplicate_papers(merged_papers)
        
        # 质量过滤
        filtered_papers = self._apply_quality_filter(unique_papers)
        
        # 排序
        if query.sort_by == 'citation_count':
            filtered_papers.sort(key=lambda p: p.citation_count, reverse=True)
        elif query.sort_by == 'published_date':
            filtered_papers.sort(
                key=lambda p: p.published_date or datetime.min, 
                reverse=True
            )
        else:
            # 默认按质量评分排序
            filtered_papers.sort(key=lambda p: p.quality_score, reverse=True)
            
        # 保存元数据
        await self._save_metadata(filtered_papers)
        
        # 更新已采集集合
        for paper in filtered_papers:
            self._harvested_ids.add(paper.paper_id)
            
        result = HarvestResult(
            query=query,
            papers=filtered_papers,
            total_found=len(merged_papers),
            source_distribution=source_distribution
        )
        
        logger.info(
            f"Harvest completed: {len(filtered_papers)} papers "
            f"from {len(all_papers)} sources"
        )
        
        return result
        
    async def _harvest_from_source(
        self, 
        harvester, 
        query: ResearchQuery
    ) -> List[PaperMetadata]:
        """
        从单个数据源采集
        
        Args:
            harvester: 采集器实例
            query: 查询条件
            
        Returns:
            论文列表
        """
        try:
            async with harvester:
                papers = await harvester.search(query)
                return papers
        except Exception as e:
            logger.error(f"Error harvesting from {harvester.source}: {e}")
            return []
            
    async def _save_metadata(self, papers: List[PaperMetadata]):
        """
        保存论文元数据
        
        Args:
            papers: 论文列表
        """
        if not papers:
            return
            
        # 加载现有数据
        existing_data = {}
        if self.metadata_file.exists():
            try:
                with open(self.metadata_file, 'r', encoding='utf-8') as f:
                    existing_data = json.load(f)
            except Exception as e:
                logger.warning(f"Failed to load existing metadata: {e}")
                
        # 合并新数据
        for paper in papers:
            existing_data[paper.paper_id] = paper.model_dump()
            
        # 保存
        try:
            with open(self.metadata_file, 'w', encoding='utf-8') as f:
                json.dump(existing_data, f, ensure_ascii=False, indent=2)
            logger.info(f"Saved {len(papers)} papers to metadata DB")
        except Exception as e:
            logger.error(f"Failed to save metadata: {e}")
            
    async def get_paper_by_id(self, paper_id: str) -> PaperMetadata:
        """
        根据ID获取论文
        
        Args:
            paper_id: 论文ID
            
        Returns:
            论文元数据
        """
        # 从存储中查找
        if self.metadata_file.exists():
            try:
                with open(self.metadata_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    if paper_id in data:
                        return PaperMetadata(**data[paper_id])
            except Exception as e:
                logger.warning(f"Failed to load paper {paper_id}: {e}")
                
        # 如果本地没有，尝试从源获取
        if paper_id.startswith('arxiv_'):
            async with self.harvesters[PaperSource.ARXIV] as harvester:
                return await harvester.fetch_paper(paper_id)
        elif paper_id.startswith('s2_'):
            async with self.harvesters[PaperSource.SEMANTIC_SCHOLAR] as harvester:
                return await harvester.fetch_paper(paper_id)
                
        return None
