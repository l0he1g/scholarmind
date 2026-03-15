"""
效果评估模块

评估经验/策略的执行效果
"""
from typing import List, Optional, Dict
from datetime import datetime
from loguru import logger

from .models import ExecutionFeedback, OutcomeStatus, ExperienceEffectiveness


class EffectivenessEvaluator:
    """
    有效性评估器
    
    职责：
    1. 收集执行反馈
    2. 计算有效性评分
    3. 更新经验权重
    """
    
    def __init__(self, config: Dict):
        self.config = config
        self.learning_rate = config.get('learning_rate', 0.1)
        
    async def record_feedback(
        self,
        plan_id: str,
        outcome_status: OutcomeStatus,
        effectiveness_score: float,
        what_worked: str,
        what_failed: Optional[str] = None,
        unexpected_issues: Optional[str] = None,
        suggestions: List[str] = None,
        experience_ids: List[str] = None
    ) -> ExecutionFeedback:
        """
        记录执行反馈
        
        Args:
            plan_id: 计划ID
            outcome_status: 执行结果状态
            effectiveness_score: 有效性评分 (0-1)
            what_worked: 有效的部分
            what_failed: 失败的部分
            unexpected_issues: 意外问题
            suggestions: 改进建议
            experience_ids: 关联的经验ID列表
            
        Returns:
            反馈记录
        """
        import uuid
        
        feedback = ExecutionFeedback(
            feedback_id=str(uuid.uuid4())[:8],
            plan_id=plan_id,
            outcome_status=outcome_status,
            effectiveness_score=effectiveness_score,
            what_worked=what_worked,
            what_failed=what_failed,
            unexpected_issues=unexpected_issues,
            suggestions=suggestions or []
        )
        
        logger.info(f"Recorded feedback {feedback.feedback_id} for plan {plan_id}")
        logger.info(f"  Outcome: {outcome_status.value}, Score: {effectiveness_score:.2f}")
        
        return feedback
        
    def calculate_effectiveness(
        self,
        outcome_status: OutcomeStatus,
        quantitative_metrics: Optional[Dict] = None
    ) -> float:
        """
        计算有效性评分
        
        Args:
            outcome_status: 结果状态
            quantitative_metrics: 定量指标（如准确率、F1等）
            
        Returns:
            有效性评分 (0-1)
        """
        # 基础分（基于状态）
        status_scores = {
            OutcomeStatus.SUCCESS: 0.9,
            OutcomeStatus.PARTIAL_SUCCESS: 0.6,
            OutcomeStatus.FAILURE: 0.2,
            OutcomeStatus.ABORTED: 0.1,
            OutcomeStatus.IN_PROGRESS: 0.5
        }
        
        base_score = status_scores.get(outcome_status, 0.5)
        
        # 定量指标调整
        if quantitative_metrics:
            metric_bonus = 0.0
            
            # 准确率
            if 'accuracy' in quantitative_metrics:
                metric_bonus += quantitative_metrics['accuracy'] * 0.1
                
            # 效率指标
            if 'speedup' in quantitative_metrics:
                metric_bonus += min(quantitative_metrics['speedup'] * 0.05, 0.1)
                
            base_score = min(base_score + metric_bonus, 1.0)
            
        return base_score
        
    def update_experience_effectiveness(
        self,
        effectiveness_record: ExperienceEffectiveness,
        new_feedback: ExecutionFeedback
    ) -> ExperienceEffectiveness:
        """
        更新经验有效性
        
        使用移动平均：
        new_effectiveness = (1 - α) * old + α * new
        
        Args:
            effectiveness_record: 现有记录
            new_feedback: 新反馈
            
        Returns:
            更新后的记录
        """
        old_score = effectiveness_record.average_effectiveness
        new_score = new_feedback.effectiveness_score
        
        # 移动平均更新
        updated_score = (
            (1 - self.learning_rate) * old_score +
            self.learning_rate * new_score
        )
        
        effectiveness_record.average_effectiveness = updated_score
        effectiveness_record.times_used += 1
        effectiveness_record.last_used_at = datetime.now()
        effectiveness_record.feedback_ids.append(new_feedback.feedback_id)
        
        if new_score >= 0.6:
            effectiveness_record.times_succeeded += 1
        else:
            effectiveness_record.times_failed += 1
            
        # 更新置信度（使用次数越多，置信度越高，但有上限）
        effectiveness_record.confidence = min(
            0.5 + effectiveness_record.times_used * 0.05,
            0.95
        )
        
        logger.info(f"Updated experience {effectiveness_record.experience_id}")
        logger.info(f"  Old score: {old_score:.3f} -> New score: {updated_score:.3f}")
        logger.info(f"  Total uses: {effectiveness_record.times_used}")
        
        return effectiveness_record
        
    def evaluate_strategy_performance(
        self,
        strategy_name: str,
        feedback_history: List[ExecutionFeedback]
    ) -> Dict:
        """
        评估策略整体表现
        
        Args:
            strategy_name: 策略名称
            feedback_history: 该策略的历史反馈
            
        Returns:
            表现统计
        """
        if not feedback_history:
            return {
                'strategy_name': strategy_name,
                'usage_count': 0,
                'average_effectiveness': 0.0,
                'success_rate': 0.0,
                'trend': 'unknown'
            }
            
        scores = [f.effectiveness_score for f in feedback_history]
        recent_scores = scores[-5:] if len(scores) >= 5 else scores
        
        # 计算趋势
        if len(scores) >= 3:
            early_avg = sum(scores[:3]) / 3
            recent_avg = sum(recent_scores) / len(recent_scores)
            
            if recent_avg > early_avg + 0.1:
                trend = 'improving'
            elif recent_avg < early_avg - 0.1:
                trend = 'declining'
            else:
                trend = 'stable'
        else:
            trend = 'insufficient_data'
            
        # 成功率
        success_count = sum(1 for f in feedback_history 
                          if f.outcome_status in [OutcomeStatus.SUCCESS, OutcomeStatus.PARTIAL_SUCCESS])
        
        return {
            'strategy_name': strategy_name,
            'usage_count': len(feedback_history),
            'average_effectiveness': sum(scores) / len(scores),
            'recent_effectiveness': sum(recent_scores) / len(recent_scores),
            'success_rate': success_count / len(feedback_history),
            'trend': trend,
            'recent_feedback_count': len([f for f in feedback_history 
                                        if (datetime.now() - f.created_at).days <= 30])
        }
