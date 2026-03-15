"""
研究规划数据模型

定义研究规划相关的数据结构
"""
from datetime import datetime
from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field
from enum import Enum


class ResearchPhase(str, Enum):
    """研究阶段"""
    PROBLEM_ANALYSIS = "problem_analysis"      # 问题分析
    LITERATURE_REVIEW = "literature_review"    # 文献调研
    METHODOLOGY = "methodology"                # 方法设计
    EXPERIMENT = "experiment"                  # 实验实施
    EVALUATION = "evaluation"                  # 评估验证
    WRITING = "writing"                        # 论文撰写


class TaskStatus(str, Enum):
    """任务状态"""
    PENDING = "pending"          # 待开始
    IN_PROGRESS = "in_progress"  # 进行中
    COMPLETED = "completed"      # 已完成
    BLOCKED = "blocked"          # 被阻塞


class ResearchStrategy(BaseModel):
    """
    研究策略
    
    基于经验推荐的研究方法
    """
    strategy_name: str = Field(..., description="策略名称")
    description: str = Field(..., description="策略描述")
    
    # 适用性评估
    suitability_score: float = Field(default=0.0, ge=0.0, le=1.0, description="适用性评分")
    confidence: float = Field(default=0.0, ge=0.0, le=1.0, description="置信度")
    
    # 策略来源
    based_on_experiences: List[str] = Field(default_factory=list, description="基于的经验ID")
    reasoning: str = Field(..., description="选择该策略的理由")
    
    # 预期效果
    expected_advantages: List[str] = Field(default_factory=list, description="预期优势")
    potential_risks: List[str] = Field(default_factory=list, description="潜在风险")


class SubTask(BaseModel):
    """子任务"""
    task_id: str = Field(..., description="任务ID")
    name: str = Field(..., description="任务名称")
    description: str = Field(..., description="任务描述")
    
    # 关联
    phase: ResearchPhase = Field(..., description="所属阶段")
    dependencies: List[str] = Field(default_factory=list, description="依赖的任务ID")
    
    # 资源需求
    estimated_hours: float = Field(default=0.0, description="预估工时")
    required_tools: List[str] = Field(default_factory=list, description="所需工具")
    required_data: List[str] = Field(default_factory=list, description="所需数据")
    
    # 参考经验
    referenced_experiences: List[str] = Field(default_factory=list, description="参考的经验ID")
    
    # 状态
    status: TaskStatus = Field(default=TaskStatus.PENDING)
    completion_criteria: str = Field(..., description="完成标准")


class Milestone(BaseModel):
    """里程碑"""
    milestone_id: str = Field(..., description="里程碑ID")
    name: str = Field(..., description="里程碑名称")
    description: str = Field(..., description="里程碑描述")
    
    # 关联任务
    deliverables: List[str] = Field(default_factory=list, description="交付物")
    associated_tasks: List[str] = Field(default_factory=list, description="关联任务")
    
    # 预期完成时间
    estimated_completion: Optional[datetime] = None


class ResourceRequirement(BaseModel):
    """资源需求"""
    # 计算资源
    gpu_hours: float = Field(default=0.0, description="GPU小时数")
    cpu_hours: float = Field(default=0.0, description="CPU小时数")
    storage_gb: float = Field(default=0.0, description="存储需求(GB)")
    
    # 数据资源
    datasets: List[str] = Field(default_factory=list, description="所需数据集")
    
    # 人力资源
    required_skills: List[str] = Field(default_factory=list, description="所需技能")
    suggested_team_size: int = Field(default=1, description="建议团队规模")
    
    # 外部资源
    required_apis: List[str] = Field(default_factory=list, description="所需API")
    external_tools: List[str] = Field(default_factory=list, description="外部工具")


class RiskAssessment(BaseModel):
    """风险评估"""
    risk_id: str = Field(..., description="风险ID")
    risk_description: str = Field(..., description="风险描述")
    likelihood: float = Field(default=0.5, ge=0.0, le=1.0, description="发生概率")
    impact: float = Field(default=0.5, ge=0.0, le=1.0, description="影响程度")
    
    # 风险评分
    risk_score: float = Field(default=0.25, description="风险评分 (likelihood * impact)")
    
    # 缓解措施
    mitigation_strategy: str = Field(..., description="缓解策略")
    contingency_plan: str = Field(..., description="应急计划")


class ResearchPlan(BaseModel):
    """
    研究规划
    
    完整的研究方案
    """
    # 基本信息
    plan_id: str = Field(..., description="规划ID")
    plan_name: str = Field(..., description="规划名称")
    original_problem: str = Field(..., description="原始研究问题")
    
    # 问题分析
    problem_breakdown: str = Field(..., description="问题拆解说明")
    key_challenges: List[str] = Field(default_factory=list, description="关键挑战")
    success_criteria: List[str] = Field(default_factory=list, description="成功标准")
    
    # 策略选择
    selected_strategy: ResearchStrategy = Field(..., description="选定的策略")
    alternative_strategies: List[ResearchStrategy] = Field(default_factory=list, description="备选策略")
    
    # 执行计划
    phases: Dict[ResearchPhase, List[SubTask]] = Field(default_factory=dict, description="各阶段任务")
    milestones: List[Milestone] = Field(default_factory=list, description="里程碑")
    
    # 资源与时间
    estimated_duration_days: int = Field(default=0, description="预估总天数")
    resource_requirement: ResourceRequirement = Field(..., description="资源需求")
    
    # 风险
    risks: List[RiskAssessment] = Field(default_factory=list, description="风险列表")
    
    # 元数据
    created_at: datetime = Field(default_factory=datetime.now)
    plan_version: str = Field(default="1.0")
    
    # 基于的经验
    based_on_experiences: List[str] = Field(default_factory=list, description="基于的经验ID")
    
    # 执行状态
    overall_progress: float = Field(default=0.0, ge=0.0, le=1.0, description="整体进度")
    
    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }


class PlanExecutionLog(BaseModel):
    """规划执行日志"""
    log_id: str = Field(..., description="日志ID")
    plan_id: str = Field(..., description="规划ID")
    
    # 执行记录
    task_id: str = Field(..., description="任务ID")
    action: str = Field(..., description="执行动作")
    timestamp: datetime = Field(default_factory=datetime.now)
    
    # 结果
    outcome: str = Field(..., description="执行结果")
    lessons_learned: Optional[str] = None
    
    # 反馈
    effectiveness_score: Optional[float] = None  # 有效性评分
    difficulty_encountered: Optional[str] = None


class ProblemProfile(BaseModel):
    """
    问题画像
    
    对用户研究问题的分析结果
    """
    problem_statement: str = Field(..., description="问题陈述")
    
    # 分类
    problem_type: str = Field(..., description="问题类型")
    domain: str = Field(..., description="所属领域")
    difficulty_level: float = Field(default=0.5, ge=0.0, le=1.0, description="难度等级")
    
    # 特征
    keywords: List[str] = Field(default_factory=list, description="关键词")
    required_capabilities: List[str] = Field(default_factory=list, description="所需能力")
    
    # 相似问题
    similar_problems: List[str] = Field(default_factory=list, description="相似问题")
    related_papers: List[str] = Field(default_factory=list, description="相关论文")
