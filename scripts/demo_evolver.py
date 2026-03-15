"""
ScholarMind - Phase 5 演示：自学习进化系统

演示效果评估、知识合并、遗忘机制
"""
import asyncio
import sys
from pathlib import Path

# 添加项目根目录到路径
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from scholarmind.core.evolver import AutoEvolver, OutcomeStatus


async def demo_feedback_recording():
    """演示反馈记录"""
    print("\n" + "=" * 70)
    print("演示 1: 反馈记录")
    print("=" * 70)
    
    evolver = AutoEvolver()
    
    # 模拟多条反馈
    feedbacks = [
        {
            'plan_id': 'plan_001',
            'outcome_status': 'success',
            'effectiveness_score': 0.85,
            'what_worked': '思维链方法在多步推理任务中效果很好',
            'what_failed': None,
            'suggestions': ['可以尝试更长的推理链'],
            'experience_ids': ['exp_chain_of_thought']
        },
        {
            'plan_id': 'plan_002',
            'outcome_status': 'partial',
            'effectiveness_score': 0.6,
            'what_worked': 'Few-shot prompting 在简单任务有效',
            'what_failed': '复杂任务下性能下降明显',
            'suggestions': ['结合思维链方法'],
            'experience_ids': ['exp_few_shot']
        },
        {
            'plan_id': 'plan_003',
            'outcome_status': 'failure',
            'effectiveness_score': 0.2,
            'what_worked': 'Baseline 方法实现了基本功能',
            'what_failed': '零样本方法在该数据集上完全失败',
            'suggestions': ['需要领域特定的 prompt'],
            'experience_ids': ['exp_zero_shot']
        }
    ]
    
    for fb in feedbacks:
        await evolver.record_feedback(**fb)
        print(f"✓ 已记录反馈: {fb['plan_id']} - {fb['outcome_status']} ({fb['effectiveness_score']})")


async def demo_experience_registration():
    """演示经验注册和有效性追踪"""
    print("\n" + "=" * 70)
    print("演示 2: 经验注册与有效性追踪")
    print("=" * 70)
    
    evolver = AutoEvolver()
    
    # 注册一些经验
    experiences = [
        ('exp_chain_of_thought', 0.7),
        ('exp_few_shot', 0.6),
        ('exp_zero_shot', 0.5),
        ('exp_retrieval_augmented', 0.8),
    ]
    
    for exp_id, init_eff in experiences:
        record = evolver.register_experience(exp_id, init_eff)
        print(f"✓ 注册经验: {exp_id} (初始有效性: {init_eff})")
    
    # 模拟多次使用并更新有效性
    print("\n模拟经验使用情况:")
    
    # 多次使用 Chain-of-Thought，效果都很好
    for i in range(5):
        feedback = await evolver.record_feedback(
            plan_id=f'plan_cot_{i}',
            outcome_status='success',
            effectiveness_score=0.9,
            what_worked='效果非常好',
            experience_ids=['exp_chain_of_thought']
        )
        
        # 更新经验有效性
        record = evolver.get_experience_effectiveness('exp_chain_of_thought')
        if record:
            record.times_used += 1
            record.update_effectiveness(0.9, evolver.config.learning_rate)
    
    record = evolver.get_experience_effectiveness('exp_chain_of_thought')
    print(f"\nexp_chain_of_thought:")
    print(f"  使用次数: {record.times_used}")
    print(f"  当前有效性: {record.average_effectiveness:.3f}")
    print(f"  置信度: {record.confidence:.3f}")


async def demo_learning_cycle():
    """演示学习周期"""
    print("\n" + "=" * 70)
    print("演示 3: 学习周期")
    print("=" * 70)
    
    # 配置：降低触发阈值以便演示
    config = {
        'learning_rate': 0.1,
        'decay_factor': 0.95,
        'auto_evolution_enabled': False,  # 手动触发
        'evolution_trigger_threshold': 5
    }
    
    evolver = AutoEvolver(config)
    
    # 添加一些反馈
    print("添加反馈到缓冲区...")
    for i in range(5):
        await evolver.record_feedback(
            plan_id=f'plan_{i}',
            outcome_status='success' if i % 2 == 0 else 'partial',
            effectiveness_score=0.7 + i * 0.05,
            what_worked=f'经验效果反馈 {i}',
            experience_ids=[f'exp_{i}']
        )
    
    print(f"缓冲区反馈数: {len(evolver.feedback_buffer)}")
    print(f"是否应该进化: {evolver.should_evolve()}")
    
    # 执行学习周期
    print("\n执行学习周期...")
    result = await evolver.run_learning_cycle()
    
    print(f"\n学习周期结果:")
    print(f"  周期ID: {result['cycle_id']}")
    print(f"  状态: {result['status']}")
    print(f"  处理反馈数: {result.get('feedback_processed', 0)}")


async def demo_forgetting():
    """演示遗忘机制"""
    print("\n" + "=" * 70)
    print("演示 4: 遗忘机制")
    print("=" * 70)
    
    from scholarmind.core.evolver import ForgettingMechanism, EvolutionConfig
    from datetime import datetime, timedelta
    
    config = EvolutionConfig(
        decay_factor=0.95,
        decay_interval_days=30,
        min_effectiveness_threshold=0.3
    )
    
    forgetting = ForgettingMechanism(config)
    
    # 创建一些有效性记录
    records = [
        # 高频使用、高有效性 - 应该保留
        {
            'id': 'exp_popular',
            'times_used': 20,
            'effectiveness': 0.85,
            'last_used': datetime.now()
        },
        # 低有效性 - 应该遗忘
        {
            'id': 'exp_ineffective',
            'times_used': 10,
            'effectiveness': 0.2,
            'last_used': datetime.now()
        },
        # 长期未使用 - 应该衰减
        {
            'id': 'exp_old',
            'times_used': 5,
            'effectiveness': 0.7,
            'last_used': datetime.now() - timedelta(days=90)
        },
        # 很少使用 - 应该废弃
        {
            'id': 'exp_rare',
            'times_used': 1,
            'effectiveness': 0.5,
            'last_used': datetime.now() - timedelta(days=45)
        }
    ]
    
    print("经验状态分析:")
    for r in records:
        record = __import__('scholarmind.core.evolver.models', fromlist=['ExperienceEffectiveness']).ExperienceEffectiveness(
            experience_id=r['id'],
            average_effectiveness=r['effectiveness'],
            times_used=r['times_used'],
            last_used_at=r['last_used']
        )
        
        # 应用时间衰减
        forgetting.apply_temporal_decay(record)
        
        should_forget = forgetting.should_forget(record)
        priority = forgetting.get_retention_priority(record)
        
        print(f"\n  {r['id']}:")
        print(f"    使用次数: {r['times_used']}, 有效性: {r['effectiveness']:.2f}")
        print(f"    衰减后相关性: {record.relevance_score:.3f}")
        print(f"    保留优先级: {priority:.3f}")
        print(f"    是否遗忘: {'是' if should_forget else '否'}")


async def demo_statistics():
    """演示统计报告"""
    print("\n" + "=" * 70)
    print("演示 5: 统计报告")
    print("=" * 70)
    
    evolver = AutoEvolver()
    
    # 注册一些经验并模拟使用
    for i in range(10):
        exp_id = f'exp_{i:03d}'
        record = evolver.register_experience(exp_id, 0.5 + i * 0.05)
        
        # 模拟使用
        record.times_used = i + 1
        record.times_succeeded = i
        
    # 生成报告
    report = evolver.export_learning_report()
    print(report)


async def main():
    """主函数"""
    print("=" * 70)
    print("ScholarMind - Phase 5: 自学习进化系统演示")
    print("=" * 70)
    print()
    print("💡 本演示展示自学习闭环的实现")
    print("   流程: 反馈记录 → 效果评估 → 知识合并 → 遗忘过时内容")
    print()
    
    try:
        await demo_feedback_recording()
        await demo_experience_registration()
        await demo_learning_cycle()
        await demo_forgetting()
        await demo_statistics()
        
        print("\n" + "=" * 70)
        print("演示完成！")
        print("=" * 70)
        
        return 0
        
    except Exception as e:
        print(f"\n❌ 错误: {e}")
        import traceback
        traceback.print_exc()
        return 1


if __name__ == "__main__":
    exit_code = asyncio.run(main())
    sys.exit(exit_code)
