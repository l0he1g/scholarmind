"""
智能采集模块

提供基于 LLM 的智能论文采集功能
"""
from .models import (
    RoundKeywords,
    SearchStrategy,
    PaperRelevanceScore,
    RoundResult,
    RankedResult,
    IntelligentHarvestResult
)
from .keyword_planner import KeywordPlanner
from .multi_round_harvester import MultiRoundHarvester
from .result_ranker import ResultRanker
from .manager import IntelligentHarvestManager

__all__ = [
    # Models
    'RoundKeywords',
    'SearchStrategy',
    'PaperRelevanceScore',
    'RoundResult',
    'RankedResult',
    'IntelligentHarvestResult',

    # Components
    'KeywordPlanner',
    'MultiRoundHarvester',
    'ResultRanker',
    'IntelligentHarvestManager',
]
