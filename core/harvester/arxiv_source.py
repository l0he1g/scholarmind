"""
arXiv 论文采集器
"""
import asyncio
from datetime import datetime
from typing import List, Optional
from urllib.parse import urlencode
import xml.etree.ElementTree as ET

from loguru import logger

from .base import BaseHarvester
from .models import PaperMetadata, ResearchQuery, PaperSource, Author


class ArxivHarvester(BaseHarvester):
    """
    arXiv 论文采集器
    
    arXiv API 文档: https://arxiv.org/help/api
    """
    
    def __init__(self, config: dict):
        super().__init__(config)
        self.source = PaperSource.ARXIV
        self.base_url = config.get('base_url', 'http://export.arxiv.org/api/query')
        self.max_results = config.get('max_results_per_query', 100)
        self.delay = config.get('delay_between_requests', 3)
        
    def _build_query_string(self, query: ResearchQuery) -> str:
        """
        构建 arXiv 查询字符串
        
        arXiv 支持的高级查询语法：
        - ti: 标题
        - au: 作者
        - abs: 摘要
        - cat: 分类
        - all: 所有字段
        """
        query_parts = []
        
        # 关键词查询
        if query.keywords:
            keyword_query = ' OR '.join([f'all:{kw}' for kw in query.keywords])
            query_parts.append(f'({keyword_query})')
            
        # 分类查询
        categories = query.domains or self.config.get('categories', [])
        if categories:
            cat_query = ' OR '.join([f'cat:{cat}' for cat in categories])
            query_parts.append(f'({cat_query})')
            
        # 组合查询
        if query_parts:
            final_query = ' AND '.join(query_parts)
        else:
            final_query = 'all:*'
            
        return final_query
        
    def _parse_xml_to_papers(self, xml_content: str) -> List[PaperMetadata]:
        """
        解析 arXiv XML 响应为论文列表
        
        Args:
            xml_content: XML 响应内容
            
        Returns:
            论文元数据列表
        """
        papers = []
        
        try:
            root = ET.fromstring(xml_content)
            
            # arXiv Atom namespace
            ns = {
                'atom': 'http://www.w3.org/2005/Atom',
                'arxiv': 'http://arxiv.org/schemas/atom'
            }
            
            for entry in root.findall('atom:entry', ns):
                try:
                    # 解析 ID
                    entry_id = entry.find('atom:id', ns).text
                    paper_id = entry_id.split('/')[-1]
                    if 'v' in paper_id:
                        paper_id = paper_id.split('v')[0]
                        
                    # 解析标题
                    title = entry.find('atom:title', ns).text
                    title = ' '.join(title.split())  # 清理空白
                    
                    # 解析作者
                    authors = []
                    for author_elem in entry.findall('atom:author', ns):
                        name = author_elem.find('atom:name', ns).text
                        affiliation = None
                        
                        # 尝试获取机构信息
                        affil_elem = author_elem.find('arxiv:affiliation', ns)
                        if affil_elem is not None:
                            affiliation = affil_elem.text
                            
                        authors.append(Author(name=name, affiliation=affiliation))
                        
                    # 解析摘要
                    abstract = entry.find('atom:summary', ns).text
                    abstract = abstract.strip() if abstract else ""
                    
                    # 解析日期
                    published_str = entry.find('atom:published', ns).text
                    updated_str = entry.find('atom:updated', ns).text
                    
                    published_date = datetime.fromisoformat(
                        published_str.replace('Z', '+00:00')
                    )
                    updated_date = datetime.fromisoformat(
                        updated_str.replace('Z', '+00:00')
                    )
                    
                    # 解析分类
                    categories = []
                    for cat_elem in entry.findall('atom:category', ns):
                        term = cat_elem.get('term')
                        if term:
                            categories.append(term)
                            
                    # 解析链接
                    url = entry_id
                    pdf_url = None
                    for link in entry.findall('atom:link', ns):
                        if link.get('title') == 'pdf':
                            pdf_url = link.get('href')
                            break
                        elif link.get('type') == 'application/pdf':
                            pdf_url = link.get('href')
                            
                    # 创建论文对象
                    paper = PaperMetadata(
                        paper_id=f"arxiv_{paper_id}",
                        title=title,
                        authors=authors,
                        abstract=abstract,
                        url=url,
                        pdf_url=pdf_url,
                        published_date=published_date,
                        updated_date=updated_date,
                        categories=categories,
                        source=self.source,
                        source_id=paper_id
                    )
                    
                    # 计算质量评分
                    paper.quality_score = self._calculate_quality_score(paper)
                    
                    papers.append(paper)
                    
                except Exception as e:
                    logger.warning(f"Failed to parse entry: {e}")
                    continue
                    
        except ET.ParseError as e:
            logger.error(f"Failed to parse XML: {e}")
            
        return papers
        
    async def search(self, query: ResearchQuery) -> List[PaperMetadata]:
        """
        搜索 arXiv 论文
        
        Args:
            query: 研究查询条件
            
        Returns:
            论文元数据列表
        """
        logger.info(f"Searching arXiv with query: {query.keywords}")
        
        query_string = self._build_query_string(query)
        max_results = min(query.max_results, self.max_results)
        
        params = {
            'search_query': query_string,
            'start': 0,
            'max_results': max_results,
            'sortBy': 'relevance' if query.sort_by == 'relevance' else 'submittedDate',
            'sortOrder': 'descending'
        }
        
        all_papers = []
        start = 0
        
        while start < max_results:
            params['start'] = start
            params['max_results'] = min(100, max_results - start)
            
            url = f"{self.base_url}?{urlencode(params)}"
            
            try:
                async with self._rate_limiter:
                    async with self.session.get(url) as response:
                        response.raise_for_status()
                        xml_content = await response.text()
                        
                papers = self._parse_xml_to_papers(xml_content)
                
                if not papers:
                    break
                    
                # 应用质量过滤
                min_quality = self.config.get('quality_filter', {}).get('min_citation_count', 0)
                filtered_papers = [p for p in papers if p.quality_score >= 0.1]
                
                all_papers.extend(filtered_papers)
                logger.info(f"Fetched {len(filtered_papers)} papers from arXiv (start={start})")
                
                start += len(papers)
                
                # 延迟，避免被限流
                await asyncio.sleep(self.delay)
                
            except Exception as e:
                logger.error(f"Error searching arXiv: {e}")
                break
                
        logger.info(f"Total papers from arXiv: {len(all_papers)}")
        return all_papers[:max_results]
        
    async def fetch_paper(self, paper_id: str) -> Optional[PaperMetadata]:
        """
        获取单篇论文详情
        
        Args:
            paper_id: 论文ID（去掉 arxiv_ 前缀）
            
        Returns:
            论文元数据
        """
        if paper_id.startswith('arxiv_'):
            paper_id = paper_id[6:]
            
        url = f"{self.base_url}?id_list={paper_id}"
        
        try:
            async with self._rate_limiter:
                async with self.session.get(url) as response:
                    response.raise_for_status()
                    xml_content = await response.text()
                    
            papers = self._parse_xml_to_papers(xml_content)
            return papers[0] if papers else None
            
        except Exception as e:
            logger.error(f"Error fetching paper {paper_id}: {e}")
            return None
