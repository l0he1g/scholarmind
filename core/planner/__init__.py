"""
研究规划引擎模块

基于经验自动生成研究方案
"""
from .models import (
    ResearchPlan,
    ResearchPhase,
    SubTask,
    Milestone,
    ResearchStrategy,
    ProblemProfile,
    ResourceRequirement,
    RiskAssessment
)
from .engine import ResearchPlanner
from .llm_client import LLMClient

__all__ = [
    # 模型类
    'ResearchPlan',
    'ResearchPhase',
    'SubTask',
    'Milestone',
    'ResearchStrategy',
    'ProblemProfile',
    'ResourceRequirement',
    'RiskAssessment',
    # 引擎类
    'ResearchPlanner',
    'LLMClient'
]
