"""
经验抽取模块

提供统一的论文经验抽取接口
"""
from .models import (
    ResearchExperience,
    ExtractedExperiences,
    MethodologyExperience,
    ProblemDecompositionExperience,
    ExperimentDesignExperience,
    FailureExperience,
    DomainKnowledgeExperience,
    ReasoningPatternExperience,
    SubProblem, Metric, Baseline, ConceptNode, ReasoningStep,
    ExperienceType
)
from .base import BaseExtractor
from .llm_extractor import LLMExtractor
from .manager import ExtractionManager
from . import prompts

__all__ = [
    # 模型类
    'ResearchExperience',
    'ExtractedExperiences',
    'MethodologyExperience',
    'ProblemDecompositionExperience',
    'ExperimentDesignExperience',
    'FailureExperience',
    'DomainKnowledgeExperience',
    'ReasoningPatternExperience',
    'SubProblem',
    'Metric',
    'Baseline',
    'ConceptNode',
    'ReasoningStep',
    'ExperienceType',
    # 抽取器类
    'BaseExtractor',
    'LLMExtractor',
    'ExtractionManager',
    # Prompts
    'prompts'
]
