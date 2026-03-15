"""
论文数据模型定义
"""
from datetime import datetime
from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field
from enum import Enum


class PaperSource(str, Enum):
    """论文来源枚举"""
    ARXIV = "arxiv"
    SEMANTIC_SCHOLAR = "semantic_scholar"
    PUBMED = "pubmed"
    PDF_UPLOAD = "pdf_upload"


class Author(BaseModel):
    """作者信息"""
    name: str
    affiliation: Optional[str] = None
    email: Optional[str] = None
    orcid: Optional[str] = None


class PaperMetadata(BaseModel):
    """论文元数据"""
    paper_id: str = Field(..., description="唯一标识符")
    title: str
    authors: List[Author]
    abstract: str
    url: str
    pdf_url: Optional[str] = None
    
    # 出版信息
    published_date: Optional[datetime] = None
    updated_date: Optional[datetime] = None
    journal: Optional[str] = None
    conference: Optional[str] = None
    
    # 分类信息
    categories: List[str] = Field(default_factory=list)
    keywords: List[str] = Field(default_factory=list)
    fields_of_study: List[str] = Field(default_factory=list)
    
    # 引用信息
    citation_count: int = 0
    reference_count: int = 0
    influential_citation_count: int = 0
    
    # 来源信息
    source: PaperSource
    source_id: str  # 原始来源ID
    
    # 质量评分
    quality_score: float = Field(default=0.0, ge=0.0, le=1.0)
    
    # 处理状态
    is_processed: bool = False
    processed_at: Optional[datetime] = None
    
    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }


class PaperContent(BaseModel):
    """论文内容（解析后的全文）"""
    paper_id: str
    
    # 章节内容
    introduction: Optional[str] = None
    related_work: Optional[str] = None
    methodology: Optional[str] = None
    experiments: Optional[str] = None
    results: Optional[str] = None
    discussion: Optional[str] = None
    conclusion: Optional[str] = None
    limitations: Optional[str] = None
    
    # 原始文本
    full_text: Optional[str] = None
    
    # 图表信息
    figures: List[Dict[str, Any]] = Field(default_factory=list)
    tables: List[Dict[str, Any]] = Field(default_factory=list)


class ResearchQuery(BaseModel):
    """研究查询条件"""
    # 关键词
    keywords: List[str] = Field(default_factory=list)
    
    # 领域过滤
    domains: List[str] = Field(default_factory=list)
    
    # 时间范围
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None
    
    # 引用数过滤
    min_citations: int = 0
    
    # 结果限制
    max_results: int = 100
    
    # 排序方式
    sort_by: str = "relevance"  # relevance, citation_count, published_date


class HarvestResult(BaseModel):
    """采集结果"""
    query: ResearchQuery
    papers: List[PaperMetadata]
    total_found: int
    harvested_at: datetime = Field(default_factory=datetime.now)
    source_distribution: Dict[str, int] = Field(default_factory=dict)
