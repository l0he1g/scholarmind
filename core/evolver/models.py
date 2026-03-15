"""
自学习进化系统数据模型

定义效果评估、经验更新、知识合并等数据结构
"""
from datetime import datetime
from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field
from enum import Enum


class OutcomeStatus(str, Enum):
    """执行结果状态"""
    SUCCESS = "success"           # 成功
    PARTIAL_SUCCESS = "partial"   # 部分成功
    FAILURE = "failure"           # 失败
    ABORTED = "aborted"           # 中止
    IN_PROGRESS = "in_progress"   # 进行中


class ExecutionFeedback(BaseModel):
    """
    执行反馈
    
    用户对计划执行效果的反馈
    """
    feedback_id: str = Field(..., description="反馈ID")
    plan_id: str = Field(..., description="关联的计划ID")
    experience_id: Optional[str] = Field(None, description="关联的经验ID")
    
    # 执行结果
    outcome_status: OutcomeStatus = Field(..., description="执行结果状态")
    effectiveness_score: float = Field(default=0.5, ge=0.0, le=1.0, description="有效性评分")
    
    # 详细反馈
    what_worked: str = Field(..., description="有效的部分")
    what_failed: Optional[str] = Field(None, description="失败的部分")
    unexpected_issues: Optional[str] = Field(None, description="意外问题")
    
    # 改进建议
    suggestions: List[str] = Field(default_factory=list, description="改进建议")
    
    # 元数据
    created_at: datetime = Field(default_factory=datetime.now)
    reported_by: str = Field(default="user", description="报告者")


class ExperienceEffectiveness(BaseModel):
    """
    经验有效性记录
    
    追踪某条经验的使用效果
    """
    experience_id: str = Field(..., description="经验ID")
    
    # 使用统计
    times_used: int = Field(default=0, description="使用次数")
    times_succeeded: int = Field(default=0, description="成功次数")
    times_failed: int = Field(default=0, description="失败次数")
    
    # 效果评分（移动平均）
    average_effectiveness: float = Field(default=0.5, ge=0.0, le=1.0, description="平均有效性")
    
    # 时间衰减
    last_used_at: Optional[datetime] = Field(None, description="最后使用时间")
    relevance_score: float = Field(default=1.0, ge=0.0, le=1.0, description="相关性评分")
    
    # 置信度
    confidence: float = Field(default=0.5, ge=0.0, le=1.0, description="置信度")
    
    # 关联反馈
    feedback_ids: List[str] = Field(default_factory=list, description="相关反馈ID")
    
    def update_effectiveness(self, new_score: float, learning_rate: float = 0.1):
        """更新有效性（移动平均）"""
        self.average_effectiveness = (
            (1 - learning_rate) * self.average_effectiveness +
            learning_rate * new_score
        )
        self.times_used += 1
        self.last_used_at = datetime.now()
        
        if new_score >= 0.6:
            self.times_succeeded += 1
        else:
            self.times_failed += 1


class ExperienceMergeCandidate(BaseModel):
    """经验合并候选"""
    source_id: str = Field(..., description="源经验ID")
    target_id: str = Field(..., description="目标经验ID")
    
    # 相似度
    similarity_score: float = Field(..., ge=0.0, le=1.0, description="相似度")
    
    # 合并建议
    can_merge: bool = Field(default=False, description="是否可以合并")
    merge_confidence: float = Field(default=0.0, ge=0.0, le=1.0, description="合并置信度")
    merge_strategy: str = Field(default="", description="合并策略")
    
    # 冲突检测
    conflicts: List[str] = Field(default_factory=list, description="冲突项")


class MergedExperience(BaseModel):
    """合并后的经验"""
    merged_id: str = Field(..., description="合并后ID")
    source_ids: List[str] = Field(..., description="源经验ID列表")
    
    # 合并内容
    merged_content: Dict[str, Any] = Field(..., description="合并后的内容")
    
    # 合并统计
    merge_date: datetime = Field(default_factory=datetime.now)
    merged_by: str = Field(default="system", description="合并者")
    
    # 继承的有效性
    inherited_effectiveness: float = Field(default=0.5, description="继承的有效性")


class LearningStatistics(BaseModel):
    """学习统计"""
    # 经验统计
    total_experiences: int = Field(default=0, description="总经验数")
    active_experiences: int = Field(default=0, description="活跃经验数")
    deprecated_experiences: int = Field(default=0, description="已废弃经验数")
    merged_experiences: int = Field(default=0, description="已合并经验数")
    
    # 使用统计
    total_usage_count: int = Field(default=0, description="总使用次数")
    total_feedback_count: int = Field(default=0, description="总反馈数")
    
    # 效果统计
    average_effectiveness: float = Field(default=0.5, description="平均有效性")
    top_performing_experiences: List[str] = Field(default_factory=list, description="表现最佳的经验")
    
    # 学习进度
    last_learning_cycle: Optional[datetime] = Field(None, description="上次学习周期")
    improvements_made: int = Field(default=0, description="改进次数")


class EvolutionConfig(BaseModel):
    """进化配置"""
    # 学习率
    learning_rate: float = Field(default=0.1, ge=0.0, le=1.0, description="学习率")
    
    # 时间衰减
    decay_factor: float = Field(default=0.95, ge=0.0, le=1.0, description="时间衰减因子")
    decay_interval_days: int = Field(default=30, description="衰减间隔（天）")
    
    # 阈值
    min_effectiveness_threshold: float = Field(default=0.3, ge=0.0, le=1.0, description="最低有效性阈值")
    merge_similarity_threshold: float = Field(default=0.85, ge=0.0, le=1.0, description="合并相似度阈值")
    
    # 清理
    cleanup_interval_days: int = Field(default=7, description="清理间隔（天）")
    min_usage_for_retention: int = Field(default=3, description="保留最小使用次数")
    
    # 自动进化
    auto_evolution_enabled: bool = Field(default=True, description="自动进化开关")
    evolution_trigger_threshold: int = Field(default=10, description="触发进化的反馈数")


class LearningCycle(BaseModel):
    """学习周期记录"""
    cycle_id: str = Field(..., description="周期ID")
    start_time: datetime = Field(default_factory=datetime.now)
    end_time: Optional[datetime] = Field(None)
    
    # 输入
    new_feedback_count: int = Field(default=0, description="新反馈数")
    
    # 处理
    experiences_updated: List[str] = Field(default_factory=list, description="更新的经验")
    experiences_deprecated: List[str] = Field(default_factory=list, description="废弃的经验")
    experiences_merged: List[str] = Field(default_factory=list, description="合并的经验")
    
    # 结果
    effectiveness_improvement: float = Field(default=0.0, description="有效性改进")
    
    # 状态
    status: str = Field(default="running", description="状态")
