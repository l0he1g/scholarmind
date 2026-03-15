"""
自学习进化系统模块

实现经验的效果评估、知识合并、遗忘机制
"""
from .models import (
    ExecutionFeedback,
    OutcomeStatus,
    ExperienceEffectiveness,
    ExperienceMergeCandidate,
    MergedExperience,
    LearningStatistics,
    EvolutionConfig,
    LearningCycle
)
from .engine import AutoEvolver
from .effectiveness_evaluator import EffectivenessEvaluator
from .knowledge_merger import KnowledgeMerger
from .forgetting_mechanism import ForgettingMechanism

__all__ = [
    # 模型类
    'ExecutionFeedback',
    'OutcomeStatus',
    'ExperienceEffectiveness',
    'ExperienceMergeCandidate',
    'MergedExperience',
    'LearningStatistics',
    'EvolutionConfig',
    'LearningCycle',
    # 引擎类
    'AutoEvolver',
    'EffectivenessEvaluator',
    'KnowledgeMerger',
    'ForgettingMechanism'
]
