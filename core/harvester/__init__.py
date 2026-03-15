"""
论文采集模块

提供统一的论文采集接口
"""
from .models import PaperMetadata, ResearchQuery, HarvestResult, PaperSource, Author
from .base import BaseHarvester
from .arxiv_source import ArxivHarvester
from .semantic_scholar_source import SemanticScholarHarvester
from .manager import HarvestManager

__all__ = [
    'PaperMetadata',
    'ResearchQuery', 
    'HarvestResult',
    'PaperSource',
    'Author',
    'BaseHarvester',
    'ArxivHarvester',
    'SemanticScholarHarvester',
    'HarvestManager'
]
