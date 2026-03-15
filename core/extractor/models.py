"""
经验数据模型定义

定义从论文中抽取的各类经验的数据结构
"""
from datetime import datetime
from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field
from enum import Enum


class ExperienceType(str, Enum):
    """经验类型枚举"""
    METHODOLOGY = "methodology"           # 研究方法论
    PROBLEM_DECOMPOSITION = "problem_decomposition"  # 问题分解
    EXPERIMENT_DESIGN = "experiment_design"          # 实验设计
    FAILURE_EXPERIENCE = "failure_experience"        # 失败经验
    DOMAIN_KNOWLEDGE = "domain_knowledge"            # 领域知识
    REASONING_PATTERN = "reasoning_pattern"          # 推理模式


class MethodologyExperience(BaseModel):
    """
    研究方法论经验
    
    描述：论文采用的研究方法、技术路线
    """
    # 方法基本信息
    paradigm: str = Field(..., description="研究范式（如实证研究/理论分析/混合）")
    method_name: str = Field(..., description="核心方法名称")
    description: str = Field(..., description="方法描述")
    
    # 创新点
    innovation: str = Field(..., description="方法创新点")
    novelty_score: float = Field(default=0.5, ge=0.0, le=1.0, description="创新性评分")
    
    # 技术组件
    components: List[str] = Field(default_factory=list, description="技术组件/工具")
    
    # 适用性
    applicable_domains: List[str] = Field(default_factory=list, description="适用领域")
    applicable_problem_types: List[str] = Field(default_factory=list, description="适用问题类型")
    
    # 前提假设
    assumptions: List[str] = Field(default_factory=list, description="方法前提假设")
    
    # 局限性
    limitations: List[str] = Field(default_factory=list, description="方法局限性")
    
    # 优势与劣势
    advantages: List[str] = Field(default_factory=list, description="优势")
    disadvantages: List[str] = Field(default_factory=list, description="劣势")
    
    # 方法选择的逻辑
    reasoning: str = Field(..., description="为什么选择这个方法")


class SubProblem(BaseModel):
    """子问题定义"""
    id: str = Field(..., description="子问题ID")
    description: str = Field(..., description="子问题描述")
    difficulty: float = Field(default=0.5, ge=0.0, le=1.0, description="难度评分")
    dependencies: List[str] = Field(default_factory=list, description="依赖的其他子问题ID")


class ProblemDecompositionExperience(BaseModel):
    """
    问题分解经验
    
    描述：复杂问题如何拆解为子问题
    """
    # 原始问题
    original_problem: str = Field(..., description="原始问题描述")
    problem_type: str = Field(..., description="问题类型")
    difficulty: float = Field(default=0.5, ge=0.0, le=1.0, description="整体难度")
    
    # 分解策略
    decomposition_strategy: str = Field(..., description="分解策略名称")
    decomposition_logic: str = Field(..., description="分解逻辑说明")
    
    # 子问题列表
    sub_problems: List[SubProblem] = Field(default_factory=list, description="子问题列表")
    
    # 分解模式
    pattern: str = Field(..., description="分解模式（如：分治/层次化/模块化）")
    
    # 解决顺序
    solution_order: List[str] = Field(default_factory=list, description="建议解决顺序（子问题ID列表）")


class Metric(BaseModel):
    """评估指标定义"""
    name: str = Field(..., description="指标名称")
    description: str = Field(..., description="指标说明")
    why_chosen: str = Field(..., description="为什么选择这个指标")


class Baseline(BaseModel):
    """基线方法定义"""
    name: str = Field(..., description="基线方法名称")
    reason: str = Field(..., description="为什么选择这个基线")


class ExperimentDesignExperience(BaseModel):
    """
    实验设计经验
    
    描述：实验如何设计、评估如何进行
    """
    # 实验目标
    objectives: List[str] = Field(default_factory=list, description="实验目标")
    
    # 数据集
    datasets: List[str] = Field(default_factory=list, description="使用的数据集")
    dataset_selection_reason: str = Field(..., description="数据集选择理由")
    
    # 评估指标
    metrics: List[Metric] = Field(default_factory=list, description="评估指标")
    
    # 基线方法
    baselines: List[Baseline] = Field(default_factory=list, description="基线方法")
    
    # 实验设置
    train_test_split: Optional[str] = Field(None, description="训练测试划分方式")
    hyperparameter_settings: Optional[str] = Field(None, description="超参数设置")
    
    # 统计检验
    statistical_tests: List[str] = Field(default_factory=list, description="统计检验方法")
    
    # 消融实验设计
    ablation_design: Optional[str] = Field(None, description="消融实验设计")


class FailureExperience(BaseModel):
    """
    失败经验
    
    描述：论文中提到的尝试过的失败方法
    """
    attempted_approach: str = Field(..., description="尝试的方法")
    why_failed: str = Field(..., description="失败原因")
    lessons_learned: str = Field(..., description="学到的教训")
    alternative_solution: Optional[str] = Field(None, description="替代解决方案")


class ConceptNode(BaseModel):
    """领域知识概念节点"""
    concept: str = Field(..., description="概念名称")
    definition: str = Field(..., description="定义")
    importance: float = Field(default=0.5, ge=0.0, le=1.0, description="重要性")
    related_concepts: List[str] = Field(default_factory=list, description="相关概念")


class DomainKnowledgeExperience(BaseModel):
    """
    领域知识经验
    
    描述：论文涉及的关键概念、定理、工具
    """
    domain: str = Field(..., description="所属领域")
    key_concepts: List[ConceptNode] = Field(default_factory=list, description="关键概念")
    key_theorems: List[str] = Field(default_factory=list, description="关键定理/原理")
    common_tools: List[str] = Field(default_factory=list, description="常用工具/框架")
    best_practices: List[str] = Field(default_factory=list, description="最佳实践")


class ReasoningStep(BaseModel):
    """推理步骤"""
    step_number: int = Field(..., description="步骤序号")
    description: str = Field(..., description="步骤描述")
    rationale: str = Field(..., description="该步骤的理由")


class ReasoningPatternExperience(BaseModel):
    """
    推理模式经验
    
    描述：论文中的思维过程、推理链条
    """
    pattern_name: str = Field(..., description="模式名称")
    context: str = Field(..., description="适用场景")
    steps: List[ReasoningStep] = Field(default_factory=list, description="推理步骤")
    key_insights: List[str] = Field(default_factory=list, description="关键洞察")


class ResearchExperience(BaseModel):
    """
    研究经验综合模型
    
    从单篇论文中抽取的完整经验
    """
    # 唯一标识
    experience_id: str = Field(..., description="经验ID")
    
    # 来源信息
    source_paper_id: str = Field(..., description="来源论文ID")
    paper_title: str = Field(..., description="论文标题")
    paper_authors: List[str] = Field(default_factory=list, description="作者列表")
    
    # 经验类型与内容
    experience_type: ExperienceType = Field(..., description="经验类型")
    content: Any = Field(..., description="经验内容（根据类型不同）")
    
    # 元数据
    extracted_at: datetime = Field(default_factory=datetime.now, description="抽取时间")
    extractor_version: str = Field(default="0.1.0", description="抽取器版本")
    
    # 质量与可信度
    confidence_score: float = Field(default=0.5, ge=0.0, le=1.0, description="置信度")
    quality_score: float = Field(default=0.5, ge=0.0, le=1.0, description="质量评分")
    
    # 使用统计
    usage_count: int = Field(default=0, description="被使用次数")
    success_count: int = Field(default=0, description="成功应用次数")
    
    # 标签
    tags: List[str] = Field(default_factory=list, description="标签")
    
    # 向量表示（用于相似度检索）
    embedding: Optional[List[float]] = Field(None, description="向量嵌入")


class ExtractedExperiences(BaseModel):
    """
    论文经验抽取结果
    
    包含从单篇论文中抽取的所有类型经验
    """
    paper_id: str = Field(..., description="论文ID")
    paper_title: str = Field(..., description="论文标题")
    
    # 各类经验
    methodology: Optional[MethodologyExperience] = None
    problem_decomposition: Optional[ProblemDecompositionExperience] = None
    experiment_design: Optional[ExperimentDesignExperience] = None
    failures: List[FailureExperience] = Field(default_factory=list)
    domain_knowledge: Optional[DomainKnowledgeExperience] = None
    reasoning_patterns: List[ReasoningPatternExperience] = Field(default_factory=list)
    
    # 抽取元数据
    extracted_at: datetime = Field(default_factory=datetime.now)
    total_experiences: int = Field(default=0, description="抽取的经验总数")
    overall_confidence: float = Field(default=0.5, ge=0.0, le=1.0, description="整体置信度")
