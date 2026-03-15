"""
Semantic Scholar 论文采集器

Semantic Scholar 提供丰富的学术数据，包括引用关系、影响力评分等
"""
import asyncio
from datetime import datetime
from typing import List, Optional
from urllib.parse import urlencode

from loguru import logger

from .base import BaseHarvester
from .models import PaperMetadata, ResearchQuery, PaperSource, Author


class SemanticScholarHarvester(BaseHarvester):
    """
    Semantic Scholar 论文采集器
    
    API 文档: https://api.semanticscholar.org/api-docs/
    """
    
    def __init__(self, config: dict):
        super().__init__(config)
        self.source = PaperSource.SEMANTIC_SCHOLAR
        self.base_url = config.get('base_url', 'https://api.semanticscholar.org/graph/v1')
        self.api_key = config.get('api_key', '')
        self.max_results = config.get('max_results_per_query', 100)
        self.delay = config.get('delay_between_requests', 1)
        
    def _get_headers(self) -> dict:
        """获取请求头"""
        headers = {
            'Accept': 'application/json',
        }
        if self.api_key:
            headers['x-api-key'] = self.api_key
        return headers
        
    def _paper_data_to_metadata(self, data: dict) -> Optional[PaperMetadata]:
        """
        将 Semantic Scholar 数据转换为论文元数据
        
        Args:
            data: API 返回的论文数据
            
        Returns:
            论文元数据
        """
        try:
            paper_id = data.get('paperId', '')
            if not paper_id:
                return None
                
            # 解析作者
            authors = []
            for author_data in data.get('authors', []):
                name = author_data.get('name', '')
                affiliation = None
                
                # 尝试获取第一作者的机构
                if 'affiliations' in author_data and author_data['affiliations']:
                    affiliation = author_data['affiliations'][0]
                    
                authors.append(Author(name=name, affiliation=affiliation))
                
            # 解析日期
            year = data.get('year')
            published_date = None
            if year:
                published_date = datetime(year, 1, 1)
                
            # 解析引用信息
            citation_count = data.get('citationCount', 0)
            influential_citation_count = data.get('influentialCitationCount', 0)
            reference_count = data.get('referenceCount', 0)
            
            # 解析分类和领域
            fields_of_study = data.get('fieldsOfStudy', []) or []
            
            # 解析期刊/会议
            venue = data.get('venue', '') or data.get('journal', '')
            publication_venue = data.get('publicationVenue', {})
            
            # 构建论文对象
            paper = PaperMetadata(
                paper_id=f"s2_{paper_id}",
                title=data.get('title', ''),
                authors=authors,
                abstract=data.get('abstract', ''),
                url=data.get('url', f"https://www.semanticscholar.org/paper/{paper_id}"),
                pdf_url=data.get('openAccessPdf', {}).get('url') if data.get('openAccessPdf') else None,
                published_date=published_date,
                journal=venue if publication_venue.get('type') == 'journal' else None,
                conference=venue if publication_venue.get('type') == 'conference' else None,
                fields_of_study=fields_of_study,
                citation_count=citation_count,
                reference_count=reference_count,
                influential_citation_count=influential_citation_count,
                source=self.source,
                source_id=paper_id
            )
            
            # 计算质量评分（Semantic Scholar 有更丰富的引用数据）
            paper.quality_score = self._calculate_quality_score(paper)
            
            return paper
            
        except Exception as e:
            logger.warning(f"Failed to parse paper data: {e}")
            return None
            
    async def search(self, query: ResearchQuery) -> List[PaperMetadata]:
        """
        搜索 Semantic Scholar 论文
        
        Args:
            query: 研究查询条件
            
        Returns:
            论文元数据列表
        """
        logger.info(f"Searching Semantic Scholar with query: {query.keywords}")
        
        # 构建查询
        query_string = ' '.join(query.keywords) if query.keywords else '*'
        
        # 构建 fields 参数（指定返回的字段）
        fields = [
            'paperId', 'title', 'abstract', 'year', 'venue', 'journal',
            'authors', 'citationCount', 'referenceCount', 'influentialCitationCount',
            'fieldsOfStudy', 'publicationVenue', 'openAccessPdf', 'url'
        ]
        
        max_results = min(query.max_results, self.max_results)
        
        all_papers = []
        offset = 0
        limit = 100  # 每页最多100条
        
        while offset < max_results:
            current_limit = min(limit, max_results - offset)
            
            params = {
                'query': query_string,
                'fields': ','.join(fields),
                'limit': current_limit,
                'offset': offset
            }
            
            # 添加领域过滤
            if query.domains:
                params['fieldsOfStudy'] = ','.join(query.domains)
            
            url = f"{self.base_url}/paper/search?{urlencode(params)}"
            
            try:
                async with self._rate_limiter:
                    async with self.session.get(
                        url, 
                        headers=self._get_headers()
                    ) as response:
                        response.raise_for_status()
                        data = await response.json()
                        
                papers_data = data.get('data', [])
                total = data.get('total', 0)
                
                if not papers_data:
                    break
                    
                # 解析论文
                for paper_data in papers_data:
                    paper = self._paper_data_to_metadata(paper_data)
                    if paper:
                        all_papers.append(paper)
                        
                logger.info(
                    f"Fetched {len(papers_data)} papers from S2 "
                    f"(offset={offset}, total={total})"
                )
                
                offset += len(papers_data)
                
                # 如果已经获取足够数量，停止
                if len(all_papers) >= max_results:
                    break
                    
                # 延迟
                await asyncio.sleep(self.delay)
                
            except Exception as e:
                logger.error(f"Error searching Semantic Scholar: {e}")
                break
                
        logger.info(f"Total papers from Semantic Scholar: {len(all_papers)}")
        return all_papers[:max_results]
        
    async def fetch_paper(self, paper_id: str) -> Optional[PaperMetadata]:
        """
        获取单篇论文详情
        
        Args:
            paper_id: 论文ID
            
        Returns:
            论文元数据
        """
        if paper_id.startswith('s2_'):
            paper_id = paper_id[3:]
            
        fields = [
            'paperId', 'title', 'abstract', 'year', 'venue', 'journal',
            'authors', 'citationCount', 'referenceCount', 'influentialCitationCount',
            'fieldsOfStudy', 'publicationVenue', 'openAccessPdf', 'url'
        ]
        
        url = f"{self.base_url}/paper/{paper_id}?fields={','.join(fields)}"
        
        try:
            async with self._rate_limiter:
                async with self.session.get(
                    url,
                    headers=self._get_headers()
                ) as response:
                    response.raise_for_status()
                    data = await response.json()
                    
            return self._paper_data_to_metadata(data)
            
        except Exception as e:
            logger.error(f"Error fetching paper {paper_id}: {e}")
            return None
            
    async def get_paper_citations(self, paper_id: str, limit: int = 100) -> List[PaperMetadata]:
        """
        获取引用该论文的其他论文
        
        Args:
            paper_id: 论文ID
            limit: 最大返回数量
            
        Returns:
            引用论文列表
        """
        if paper_id.startswith('s2_'):
            paper_id = paper_id[3:]
            
        fields = ['paperId', 'title', 'authors', 'year', 'citationCount']
        url = f"{self.base_url}/paper/{paper_id}/citations?fields={','.join(fields)}&limit={limit}"
        
        try:
            async with self._rate_limiter:
                async with self.session.get(
                    url,
                    headers=self._get_headers()
                ) as response:
                    response.raise_for_status()
                    data = await response.json()
                    
            papers = []
            for citing_data in data.get('data', []):
                paper_data = citing_data.get('citingPaper', {})
                paper = self._paper_data_to_metadata(paper_data)
                if paper:
                    papers.append(paper)
                    
            return papers
            
        except Exception as e:
            logger.error(f"Error fetching citations: {e}")
            return []
