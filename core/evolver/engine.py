"""
自学习进化引擎

整合效果评估、知识合并、遗忘机制，实现完整的自学习闭环
"""
from datetime import datetime
from typing import List, Dict, Optional
from loguru import logger

from .models import (
    EvolutionConfig, LearningCycle, LearningStatistics,
    ExperienceEffectiveness, ExecutionFeedback
)
from .effectiveness_evaluator import EffectivenessEvaluator
from .knowledge_merger import KnowledgeMerger
from .forgetting_mechanism import ForgettingMechanism


class AutoEvolver:
    """
    自动进化引擎
    
    完整的自学习闭环：
    1. 收集反馈 → 2. 评估效果 → 3. 更新权重 → 4. 合并知识 → 5. 遗忘过时内容
    
    调用流程：
    ```python
    evolver = AutoEvolver(config)
    
    # 1. 记录反馈
    feedback = await evolver.record_feedback(...)
    
    # 2. 触发学习周期（达到阈值时）
    if evolver.should_evolve():
        results = await evolver.run_learning_cycle()
    ```
    """
    
    def __init__(self, config: Optional[Dict] = None):
        """
        初始化进化引擎
        
        Args:
            config: 配置字典
        """
        self.config = EvolutionConfig(**(config or {}))
        
        # 初始化子模块
        self.evaluator = EffectivenessEvaluator(self.config.dict())
        self.merger = KnowledgeMerger(self.config.dict())
        self.forgetting = ForgettingMechanism(self.config)
        
        # 状态
        self.feedback_buffer: List[ExecutionFeedback] = []
        self.effectiveness_records: Dict[str, ExperienceEffectiveness] = {}
        self.learning_cycles: List[LearningCycle] = []
        self.statistics = LearningStatistics()
        
        logger.info("AutoEvolver initialized")
        logger.info(f"  Learning rate: {self.config.learning_rate}")
        logger.info(f"  Decay factor: {self.config.decay_factor}")
        logger.info(f"  Auto evolution: {self.config.auto_evolution_enabled}")
        
    async def record_feedback(
        self,
        plan_id: str,
        outcome_status: str,
        effectiveness_score: float,
        what_worked: str,
        what_failed: Optional[str] = None,
        unexpected_issues: Optional[str] = None,
        suggestions: List[str] = None,
        experience_ids: List[str] = None
    ) -> ExecutionFeedback:
        """
        记录执行反馈
        
        这是自学习闭环的入口点
        
        Args:
            plan_id: 计划ID
            outcome_status: 结果状态 (success/partial/failure/aborted)
            effectiveness_score: 有效性评分 (0-1)
            what_worked: 有效的部分
            what_failed: 失败的部分
            unexpected_issues: 意外问题
            suggestions: 改进建议
            experience_ids: 关联的经验ID
            
        Returns:
            反馈记录
        """
        from .models import OutcomeStatus
        
        # 转换状态字符串
        status = OutcomeStatus(outcome_status)
        
        # 创建反馈
        feedback = await self.evaluator.record_feedback(
            plan_id=plan_id,
            outcome_status=status,
            effectiveness_score=effectiveness_score,
            what_worked=what_worked,
            what_failed=what_failed,
            unexpected_issues=unexpected_issues,
            suggestions=suggestions,
            experience_ids=experience_ids
        )
        
        # 添加到缓冲区
        self.feedback_buffer.append(feedback)
        self.statistics.total_feedback_count += 1
        
        logger.info(f"Feedback recorded: {feedback.feedback_id}")
        logger.info(f"  Buffer size: {len(self.feedback_buffer)}")
        
        # 自动触发进化
        if self.config.auto_evolution_enabled and self.should_evolve():
            logger.info("Auto-triggering learning cycle...")
            await self.run_learning_cycle()
            
        return feedback
        
    def should_evolve(self) -> bool:
        """
        判断是否应该触发进化
        
        Returns:
            是否应该进化
        """
        # 基于反馈数量
        if len(self.feedback_buffer) >= self.config.evolution_trigger_threshold:
            return True
            
        # 检查上次进化时间
        if self.learning_cycles:
            last_cycle = self.learning_cycles[-1]
            days_since = (datetime.now() - last_cycle.start_time).days
            if days_since >= self.config.cleanup_interval_days:
                return True
                
        return False
        
    async def run_learning_cycle(
        self,
        experiences: List[Dict] = None,
        embeddings: Dict[str, any] = None
    ) -> Dict:
        """
        执行学习周期
        
        完整的自学习流程：
        1. 处理反馈 → 更新经验有效性
        2. 查找并合并相似经验
        3. 清理过时经验
        4. 更新统计
        
        Args:
            experiences: 经验列表（可选）
            embeddings: 经验嵌入（可选）
            
        Returns:
            学习周期结果
        """
        import uuid
        
        cycle_id = str(uuid.uuid4())[:8]
        logger.info("=" * 60)
        logger.info(f"Starting Learning Cycle: {cycle_id}")
        logger.info("=" * 60)
        
        cycle = LearningCycle(
            cycle_id=cycle_id,
            new_feedback_count=len(self.feedback_buffer)
        )
        
        try:
            # Step 1: 处理反馈，更新经验有效性
            logger.info("[Step 1/4] Processing feedback...")
            await self._process_feedback()
            
            # Step 2: 合并相似经验
            if experiences and embeddings:
                logger.info("[Step 2/4] Merging similar experiences...")
                merged = await self._merge_experiences(experiences, embeddings)
                cycle.experiences_merged = [m.merged_id for m in merged]
            else:
                logger.info("[Step 2/4] Skipping merge (no experiences provided)")
                
            # Step 3: 清理过时经验
            if experiences:
                logger.info("[Step 3/4] Cleaning up outdated experiences...")
                cleanup_result = self._cleanup_experiences(experiences)
                cycle.experiences_deprecated = cleanup_result.get('deprecated', [])
            else:
                logger.info("[Step 3/4] Skipping cleanup (no experiences provided)")
                
            # Step 4: 更新统计
            logger.info("[Step 4/4] Updating statistics...")
            self._update_statistics()
            
            # 完成周期
            cycle.end_time = datetime.now()
            cycle.status = "completed"
            self.learning_cycles.append(cycle)
            
            # 清空反馈缓冲区
            processed_count = len(self.feedback_buffer)
            self.feedback_buffer = []
            
            logger.info("=" * 60)
            logger.info(f"Learning Cycle {cycle_id} Completed")
            logger.info(f"  Processed {processed_count} feedback")
            logger.info(f"  Updated {len(cycle.experiences_updated)} experiences")
            logger.info(f"  Merged {len(cycle.experiences_merged)} experiences")
            logger.info(f"  Deprecated {len(cycle.experiences_deprecated)} experiences")
            logger.info("=" * 60)
            
            return {
                'cycle_id': cycle_id,
                'status': 'success',
                'feedback_processed': processed_count,
                'experiences_updated': len(cycle.experiences_updated),
                'experiences_merged': len(cycle.experiences_merged),
                'experiences_deprecated': len(cycle.experiences_deprecated)
            }
            
        except Exception as e:
            logger.error(f"Learning cycle failed: {e}")
            cycle.status = "failed"
            self.learning_cycles.append(cycle)
            
            return {
                'cycle_id': cycle_id,
                'status': 'failed',
                'error': str(e)
            }
            
    async def _process_feedback(self):
        """处理反馈缓冲区"""
        for feedback in self.feedback_buffer:
            # 这里假设每条反馈关联某些经验
            # 实际实现中需要从 plan_id 反查相关的经验
            # 简化处理：更新全局统计
            pass
            
    async def _merge_experiences(
        self,
        experiences: List[Dict],
        embeddings: Dict
    ) -> List:
        """合并相似经验"""
        candidates = await self.merger.find_merge_candidates(experiences, embeddings)
        
        merged = []
        for candidate in candidates[:5]:  # 每次最多合并5对
            if not candidate.can_merge:
                continue
                
            # 查找经验数据
            exp1 = next((e for e in experiences if e.get('id') == candidate.source_id), None)
            exp2 = next((e for e in experiences if e.get('id') == candidate.target_id), None)
            
            if exp1 and exp2:
                # 执行合并
                merged_exp = await self.merger.merge_experiences(candidate, exp1, exp2)
                merged.append(merged_exp)
                
        return merged
        
    def _cleanup_experiences(self, experiences: List[Dict]) -> Dict:
        """清理过时经验"""
        return self.forgetting.cleanup_experiences(
            experiences,
            self.effectiveness_records
        )
        
    def _update_statistics(self):
        """更新统计信息"""
        if not self.effectiveness_records:
            return
            
        scores = [r.average_effectiveness for r in self.effectiveness_records.values()]
        self.statistics.average_effectiveness = sum(scores) / len(scores)
        self.statistics.total_experiences = len(self.effectiveness_records)
        self.statistics.last_learning_cycle = datetime.now()
        
    def get_experience_effectiveness(self, experience_id: str) -> Optional[ExperienceEffectiveness]:
        """
        获取经验有效性
        
        Args:
            experience_id: 经验ID
            
        Returns:
            有效性记录（如果不存在则返回None）
        """
        return self.effectiveness_records.get(experience_id)
        
    def register_experience(
        self,
        experience_id: str,
        initial_effectiveness: float = 0.5
    ) -> ExperienceEffectiveness:
        """
        注册新经验
        
        Args:
            experience_id: 经验ID
            initial_effectiveness: 初始有效性
            
        Returns:
            创建的有效性记录
        """
        record = ExperienceEffectiveness(
            experience_id=experience_id,
            average_effectiveness=initial_effectiveness,
            times_used=0,
            times_succeeded=0,
            times_failed=0,
            confidence=0.3  # 新经验置信度较低
        )
        
        self.effectiveness_records[experience_id] = record
        self.statistics.total_experiences += 1
        
        logger.info(f"Registered new experience: {experience_id}")
        
        return record
        
    def get_statistics(self) -> Dict:
        """
        获取学习统计
        
        Returns:
            统计信息字典
        """
        return {
            'total_experiences': self.statistics.total_experiences,
            'total_feedback': self.statistics.total_feedback_count,
            'average_effectiveness': self.statistics.average_effectiveness,
            'learning_cycles_completed': len(self.learning_cycles),
            'pending_feedback': len(self.feedback_buffer),
            'config': {
                'learning_rate': self.config.learning_rate,
                'decay_factor': self.config.decay_factor,
                'auto_evolution': self.config.auto_evolution_enabled
            }
        }
        
    def export_learning_report(self) -> str:
        """
        导出学习报告
        
        Returns:
            格式化的报告文本
        """
        lines = []
        lines.append("=" * 70)
        lines.append("ScholarMind 自学习进化报告")
        lines.append("=" * 70)
        
        # 统计
        stats = self.get_statistics()
        lines.append(f"\n📊 整体统计")
        lines.append(f"   总经验数: {stats['total_experiences']}")
        lines.append(f"   总反馈数: {stats['total_feedback']}")
        lines.append(f"   平均有效性: {stats['average_effectiveness']:.3f}")
        lines.append(f"   完成学习周期: {stats['learning_cycles_completed']}")
        
        # 配置
        lines.append(f"\n⚙️  进化配置")
        lines.append(f"   学习率: {stats['config']['learning_rate']}")
        lines.append(f"   时间衰减: {stats['config']['decay_factor']}")
        lines.append(f"   自动进化: {'开启' if stats['config']['auto_evolution'] else '关闭'}")
        
        # 最近的学习周期
        if self.learning_cycles:
            lines.append(f"\n🔄 最近学习周期")
            for cycle in self.learning_cycles[-3:]:
                lines.append(f"   {cycle.cycle_id}: {cycle.status}")
                lines.append(f"     处理反馈: {cycle.new_feedback_count}")
                lines.append(f"     合并经验: {len(cycle.experiences_merged)}")
                
        # 表现最佳的经验
        if self.effectiveness_records:
            top_exp = sorted(
                self.effectiveness_records.values(),
                key=lambda x: x.average_effectiveness,
                reverse=True
            )[:5]
            
            lines.append(f"\n🏆 表现最佳的经验")
            for exp in top_exp:
                lines.append(f"   {exp.experience_id}: {exp.average_effectiveness:.3f} "
                           f"(使用{exp.times_used}次)")
                           
        lines.append("\n" + "=" * 70)
        
        return '\n'.join(lines)
