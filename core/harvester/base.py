"""
论文采集器基类
"""
from abc import ABC, abstractmethod
from typing import List, AsyncIterator
import asyncio
import aiohttp
from loguru import logger

from .models import PaperMetadata, ResearchQuery, PaperSource


class BaseHarvester(ABC):
    """论文采集器基类"""
    
    def __init__(self, config: dict):
        self.config = config
        self.source: PaperSource = None
        self.session: aiohttp.ClientSession = None
        self._rate_limiter = asyncio.Semaphore(
            config.get('max_concurrent', 3)
        )
        
    async def __aenter__(self):
        """异步上下文管理器入口"""
        timeout = aiohttp.ClientTimeout(total=60)
        self.session = aiohttp.ClientSession(timeout=timeout)
        return self
        
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """异步上下文管理器出口"""
        if self.session:
            await self.session.close()
            
    @abstractmethod
    async def search(self, query: ResearchQuery) -> List[PaperMetadata]:
        """
        搜索论文
        
        Args:
            query: 研究查询条件
            
        Returns:
            论文元数据列表
        """
        pass
        
    @abstractmethod
    async def fetch_paper(self, paper_id: str) -> PaperMetadata:
        """
        获取单篇论文详情
        
        Args:
            paper_id: 论文ID
            
        Returns:
            论文元数据
        """
        pass
        
    async def search_stream(self, query: ResearchQuery) -> AsyncIterator[PaperMetadata]:
        """
        流式搜索论文（边获取边返回）
        
        Args:
            query: 研究查询条件
            
        Yields:
            论文元数据
        """
        papers = await self.search(query)
        for paper in papers:
            yield paper
            
    async def _make_request(self, url: str, **kwargs) -> dict:
        """
        发起HTTP请求（带限流）
        
        Args:
            url: 请求URL
            **kwargs: 其他请求参数
            
        Returns:
            响应数据
        """
        async with self._rate_limiter:
            try:
                async with self.session.get(url, **kwargs) as response:
                    response.raise_for_status()
                    
                    # 根据内容类型解析
                    content_type = response.headers.get('Content-Type', '')
                    if 'application/json' in content_type:
                        return await response.json()
                    elif 'application/xml' in content_type or 'text/xml' in content_type:
                        text = await response.text()
                        import xmltodict
                        return xmltodict.parse(text)
                    else:
                        return await response.text()
                        
            except aiohttp.ClientError as e:
                logger.error(f"Request failed: {url}, error: {e}")
                raise
                
    def _calculate_quality_score(self, paper: PaperMetadata) -> float:
        """
        计算论文质量评分
        
        评分维度：
        1. 引用数（40%）
        2. 作者影响力（20%）
        3. 发表 venue 等级（20%）
        4. 内容完整性（20%）
        
        Args:
            paper: 论文元数据
            
        Returns:
            质量评分 (0-1)
        """
        score = 0.0
        
        # 引用数评分
        citations = paper.citation_count
        if citations >= 1000:
            score += 0.4
        elif citations >= 100:
            score += 0.3
        elif citations >= 10:
            score += 0.2
        elif citations > 0:
            score += 0.1
            
        # 作者数量（间接反映合作规模）
        if len(paper.authors) >= 3:
            score += 0.1
        elif len(paper.authors) > 0:
            score += 0.05
            
        # 是否有期刊/会议信息
        if paper.journal or paper.conference:
            score += 0.1
            
        # 摘要完整性
        if paper.abstract and len(paper.abstract) > 200:
            score += 0.1
            
        # PDF 可用性
        if paper.pdf_url:
            score += 0.1
            
        return min(score, 1.0)
