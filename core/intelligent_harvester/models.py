"""
智能采集系统数据模型

定义用于智能论文采集的数据结构
"""
from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime


class RoundKeywords(BaseModel):
    """单轮搜索关键词配置"""
    round_number: int = Field(description="轮次编号")
    keywords: List[str] = Field(description="主要关键词")
    alternative_keywords: List[str] = Field(default_factory=list, description="备选关键词")
    domains: List[str] = Field(default_factory=list, description="arXiv 分类")
    time_range: Optional[dict] = Field(None, description="时间范围 {start, end}")
    max_results: int = Field(50, description="最大结果数")
    sort_by: str = Field("relevance", description="排序方式")
    rationale: str = Field("", description="配置理由")


class SearchStrategy(BaseModel):
    """完整搜索策略"""
    strategy_id: str = Field(description="策略唯一标识")
    user_query: str = Field(description="用户原始查询")
    analysis: str = Field(description="对用户需求的分析")
    estimated_difficulty: float = Field(0.5, ge=0.0, le=1.0, description="预计难度")
    rounds: List[RoundKeywords] = Field(description="多轮搜索计划", default_factory=list)
    total_estimated_results: int = Field(100, description="预计总结果数")
    created_at: datetime = Field(default_factory=datetime.now)


class PaperRelevanceScore(BaseModel):
    """论文相关性评分"""
    paper_id: str = Field(description="论文 ID")
    relevance_score: float = Field(ge=0.0, le=1.0, description="相关性分数 (0-1)")
    reasoning: str = Field("", description="评分理由")
    key_contributions: List[str] = Field(default_factory=list, description="主要贡献点")
    suggested_tags: List[str] = Field(default_factory=list, description="建议标签")


class RoundResult(BaseModel):
    """单轮采集结果"""
    round_number: int = Field(description="轮次编号")
    keywords_used: List[str] = Field(description="使用的关键词")
    papers_found: int = Field(0, description="发现的论文数")
    unique_papers: int = Field(0, description="去重后的论文数")
    papers: List = Field(default_factory=list, description="论文列表")
    execution_time: float = Field(0.0, description="执行时间（秒）")
    quality_score: float = Field(0.0, description="该轮次质量评分")


class RankedResult(BaseModel):
    """排序后的采集结果"""
    user_query: str = Field(description="用户查询")
    total_papers: int = Field(0, description="总论文数")
    ranked_papers: List = Field(default_factory=list, description="按相关性排序的论文")
    relevance_scores: List[PaperRelevanceScore] = Field(default_factory=list, description="相关性评分详情")
    categories: dict = Field(default_factory=dict, description="论文分类")
    summary: str = Field("", description="结果摘要")
    statistics: dict = Field(default_factory=dict, description="统计信息")
    ranked_at: datetime = Field(default_factory=datetime.now)


class IntelligentHarvestResult(BaseModel):
    """完整智能采集结果"""
    user_query: str
    strategy: SearchStrategy
    round_results: List[RoundResult]
    ranked_result: RankedResult
    total_time: float = Field(0.0, description="总执行时间（秒）")
