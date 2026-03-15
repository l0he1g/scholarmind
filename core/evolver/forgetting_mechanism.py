"""
遗忘机制模块

清理过时或无效的经验
"""
from datetime import datetime, timedelta
from typing import List, Dict
from loguru import logger

from .models import ExperienceEffectiveness, EvolutionConfig


class ForgettingMechanism:
    """
    遗忘机制
    
    职责：
    1. 时间衰减计算
    2. 低有效性经验识别
    3. 清理决策
    """
    
    def __init__(self, config: EvolutionConfig):
        self.config = config
        
    def apply_temporal_decay(
        self,
        effectiveness_record: ExperienceEffectiveness
    ) -> ExperienceEffectiveness:
        """
        应用时间衰减
        
        长时间未使用的经验逐渐降低相关性
        
        Args:
            effectiveness_record: 有效性记录
            
        Returns:
            更新后的记录
        """
        if not effectiveness_record.last_used_at:
            # 从未使用，大幅衰减
            effectiveness_record.relevance_score *= 0.5
            return effectiveness_record
            
        # 计算时间差
        days_since_use = (datetime.now() - effectiveness_record.last_used_at).days
        
        # 应用指数衰减
        decay_periods = days_since_use / self.config.decay_interval_days
        decay_factor = self.config.decay_factor ** decay_periods
        
        old_score = effectiveness_record.relevance_score
        effectiveness_record.relevance_score *= decay_factor
        
        logger.debug(f"Applied decay to {effectiveness_record.experience_id}")
        logger.debug(f"  Days since use: {days_since_use}")
        logger.debug(f"  Relevance: {old_score:.3f} -> {effectiveness_record.relevance_score:.3f}")
        
        return effectiveness_record
        
    def should_forget(
        self,
        effectiveness_record: ExperienceEffectiveness
    ) -> bool:
        """
        判断是否应该遗忘某条经验
        
        决策因素：
        1. 有效性评分过低
        2. 使用时间过久
        3. 使用次数过少
        4. 相关性评分过低
        
        Args:
            effectiveness_record: 有效性记录
            
        Returns:
            是否应该遗忘
        """
        reasons = []
        
        # 1. 有效性检查
        if effectiveness_record.average_effectiveness < self.config.min_effectiveness_threshold:
            reasons.append(f"low_effectiveness({effectiveness_record.average_effectiveness:.2f})")
            
        # 2. 相关性检查
        if effectiveness_record.relevance_score < 0.3:
            reasons.append(f"low_relevance({effectiveness_record.relevance_score:.2f})")
            
        # 3. 使用频率检查
        if effectiveness_record.times_used < self.config.min_usage_for_retention:
            # 但如果是最近添加的，给予宽限
            if effectiveness_record.last_used_at:
                days_since = (datetime.now() - effectiveness_record.last_used_at).days
                if days_since > 60:  # 超过60天仍未使用足够次数
                    reasons.append(f"low_usage({effectiveness_record.times_used})")
                    
        # 4. 失败率检查
        if effectiveness_record.times_used >= 5:  # 至少使用5次才判断
            failure_rate = effectiveness_record.times_failed / effectiveness_record.times_used
            if failure_rate > 0.7:  # 失败率超过70%
                reasons.append(f"high_failure_rate({failure_rate:.1%})")
                
        should_forget = len(reasons) > 0
        
        if should_forget:
            logger.info(f"Experience {effectiveness_record.experience_id} marked for forgetting")
            logger.info(f"  Reasons: {', '.join(reasons)}")
            
        return should_forget
        
    def cleanup_experiences(
        self,
        experiences: List[Dict],
        effectiveness_records: Dict[str, ExperienceEffectiveness]
    ) -> Dict:
        """
        清理经验
        
        Args:
            experiences: 经验列表
            effectiveness_records: 有效性记录字典
            
        Returns:
            清理结果统计
        """
        logger.info("Starting experience cleanup...")
        
        # 1. 应用时间衰减
        for record in effectiveness_records.values():
            self.apply_temporal_decay(record)
            
        # 2. 识别待清理经验
        to_forget = []
        to_deprecate = []
        
        for exp_id, record in effectiveness_records.items():
            if self.should_forget(record):
                to_forget.append(exp_id)
            elif record.relevance_score < 0.5:
                # 相关性降低但不至于遗忘，标记为废弃
                to_deprecate.append(exp_id)
                
        # 3. 执行清理
        result = {
            'total_experiences': len(experiences),
            'forgotten': [],
            'deprecated': [],
            'retained': [],
            'stats': {
                'forgotten_count': len(to_forget),
                'deprecated_count': len(to_deprecate),
                'retained_count': len(experiences) - len(to_forget) - len(to_deprecate)
            }
        }
        
        for exp in experiences:
            exp_id = exp.get('id')
            
            if exp_id in to_forget:
                result['forgotten'].append(exp_id)
                logger.info(f"Forgotten: {exp_id}")
            elif exp_id in to_deprecate:
                exp['status'] = 'deprecated'
                result['deprecated'].append(exp_id)
                logger.info(f"Deprecated: {exp_id}")
            else:
                result['retained'].append(exp_id)
                
        logger.info(f"Cleanup complete: {len(to_forget)} forgotten, {len(to_deprecate)} deprecated")
        
        return result
        
    def get_retention_priority(
        self,
        effectiveness_record: ExperienceEffectiveness
    ) -> float:
        """
        计算经验保留优先级
        
        优先级 = 有效性 × 相关性 × (1 + log(使用次数))
        
        Args:
            effectiveness_record: 有效性记录
            
        Returns:
            优先级分数（越高越应该保留）
        """
        import math
        
        priority = (
            effectiveness_record.average_effectiveness *
            effectiveness_record.relevance_score *
            (1 + math.log(1 + effectiveness_record.times_used))
        )
        
        return priority
        
    def optimize_storage(
        self,
        experiences: List[Dict],
        effectiveness_records: Dict[str, ExperienceEffectiveness],
        max_size: int = 10000
    ) -> List[Dict]:
        """
        优化存储空间
        
        当经验数量超过限制时，保留高优先级的
        
        Args:
            experiences: 经验列表
            effectiveness_records: 有效性记录
            max_size: 最大经验数
            
        Returns:
            优化后的经验列表
        """
        if len(experiences) <= max_size:
            return experiences
            
        logger.info(f"Optimizing storage: {len(experiences)} -> {max_size}")
        
        # 计算每条经验的优先级
        priorities = []
        for exp in experiences:
            exp_id = exp.get('id')
            record = effectiveness_records.get(exp_id)
            
            if record:
                priority = self.get_retention_priority(record)
            else:
                # 没有使用记录的经验，给予中等优先级
                priority = 0.3
                
            priorities.append((exp, priority))
            
        # 按优先级排序
        priorities.sort(key=lambda x: x[1], reverse=True)
        
        # 保留前 max_size 个
        retained = [exp for exp, _ in priorities[:max_size]]
        forgotten = [exp for exp, _ in priorities[max_size:]]
        
        logger.info(f"Retained {len(retained)}, forgotten {len(forgotten)}")
        
        # 记录被遗忘的
        for exp, _ in priorities[max_size:]:
            logger.info(f"  Forgotten (storage limit): {exp.get('id')}")
            
        return retained
