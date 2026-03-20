"""
ScholarMind - Phase 5 演示：自学习进化系统

演示效果评估、知识合并、遗忘机制
"""
import asyncio
import json
import sys
from pathlib import Path
from datetime import datetime, timedelta

# 添加项目根目录到路径
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from core.evolver import AutoEvolver, OutcomeStatus, ForgettingMechanism, EvolutionConfig


def load_real_experience_ids(data_dir: Path = None):
    """从真实经验数据中加载 experience_id 列表"""
    if data_dir is None:
        data_dir = project_root / 'data' / 'experiences'

    experience_ids = []
    experience_files = list(data_dir.glob('*.json'))

    for exp_file in experience_files:
        try:
            with open(exp_file, 'r', encoding='utf-8') as f:
                exp_data = json.load(f)
                experience_ids.append(exp_data['paper_id'])
        except Exception:
            pass

    return experience_ids


async def demo_feedback_recording():
    """演示反馈记录 - 使用真实经验ID"""
    print("\n" + "=" * 70)
    print("演示 1: 反馈记录")
    print("=" * 70)

    # 获取真实经验ID
    real_exp_ids = load_real_experience_ids()

    if not real_exp_ids:
        print("⚠️  未找到真实经验数据，请先运行 extraction.py")
        return

    evolver = AutoEvolver()

    # 使用真实经验ID创建反馈
    feedbacks = [
        {
            'plan_id': f'plan_{real_exp_ids[0]}_001',
            'outcome_status': 'success',
            'effectiveness_score': 0.85,
            'what_worked': f'使用 {real_exp_ids[0]} 的方法效果很好',
            'what_failed': None,
            'suggestions': ['可以尝试更长的推理链'],
            'experience_ids': [real_exp_ids[0]] if real_exp_ids else []
        },
    ]

    # 如果有多个经验，添加更多反馈
    if len(real_exp_ids) > 1:
        feedbacks.append({
            'plan_id': f'plan_{real_exp_ids[1]}_001',
            'outcome_status': 'partial',
            'effectiveness_score': 0.6,
            'what_worked': f'使用 {real_exp_ids[1]} 的方法在简单任务有效',
            'what_failed': '复杂任务下性能下降明显',
            'suggestions': ['结合其他方法'],
            'experience_ids': [real_exp_ids[1]]
        })

    for fb in feedbacks:
        await evolver.record_feedback(**fb)
        print(f"✓ 已记录反馈: {fb['plan_id']} - {fb['outcome_status']} ({fb['effectiveness_score']})")


async def demo_experience_registration():
    """演示经验注册和有效性追踪 - 使用真实经验ID"""
    print("\n" + "=" * 70)
    print("演示 2: 经验注册与有效性追踪")
    print("=" * 70)

    # 获取真实经验ID
    real_exp_ids = load_real_experience_ids()

    if not real_exp_ids:
        print("⚠️  未找到真实经验数据，请先运行 extraction.py")
        return

    evolver = AutoEvolver()

    # 使用真实经验ID注册
    for i, exp_id in enumerate(real_exp_ids):
        init_eff = 0.5 + (i % 5) * 0.1  # 分配不同的初始有效性
        record = evolver.register_experience(exp_id, init_eff)
        print(f"✓ 注册经验: {exp_id} (初始有效性: {init_eff})")

    # 模拟使用第一个经验并更新有效性
    if real_exp_ids:
        first_exp = real_exp_ids[0]
        print(f"\n模拟经验使用情况 ({first_exp}):")

        for i in range(5):
            await evolver.record_feedback(
                plan_id=f'plan_{first_exp}_{i}',
                outcome_status='success',
                effectiveness_score=0.9,
                what_worked='效果非常好',
                experience_ids=[first_exp]
            )

            # 更新经验有效性
            record = evolver.get_experience_effectiveness(first_exp)
            if record:
                record.times_used += 1
                record.update_effectiveness(0.9, evolver.config.learning_rate)

        record = evolver.get_experience_effectiveness(first_exp)
        if record:
            print(f"\n{first_exp}:")
            print(f"  使用次数: {record.times_used}")
            print(f"  当前有效性: {record.average_effectiveness:.3f}")
            print(f"  置信度: {record.confidence:.3f}")


async def demo_learning_cycle():
    """演示学习周期 - 使用真实经验ID"""
    print("\n" + "=" * 70)
    print("演示 3: 学习周期")
    print("=" * 70)

    # 获取真实经验ID
    real_exp_ids = load_real_experience_ids()

    if not real_exp_ids:
        print("⚠️  未找到真实经验数据，请先运行 extraction.py")
        return

    # 配置：降低触发阈值以便演示
    config = {
        'learning_rate': 0.1,
        'decay_factor': 0.95,
        'auto_evolution_enabled': False,  # 手动触发
        'evolution_trigger_threshold': 5
    }

    evolver = AutoEvolver(config)

    # 注册真实经验
    for exp_id in real_exp_ids:
        evolver.register_experience(exp_id, 0.7)

    # 添加反馈到缓冲区
    print("添加反馈到缓冲区...")
    for i in range(min(5, len(real_exp_ids))):
        exp_id = real_exp_ids[i % len(real_exp_ids)]
        await evolver.record_feedback(
            plan_id=f'plan_{exp_id}_{i}',
            outcome_status='success' if i % 2 == 0 else 'partial',
            effectiveness_score=0.7 + i * 0.05,
            what_worked=f'经验 {exp_id} 效果反馈 {i}',
            experience_ids=[exp_id]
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

    config = EvolutionConfig(
        decay_factor=0.95,
        decay_interval_days=30,
        min_effectiveness_threshold=0.3
    )

    forgetting = ForgettingMechanism(config)

    # 创建一些有效性记录 - 模拟不同使用情况
    from core.evolver.models import ExperienceEffectiveness

    records = [
        # 高频使用、高有效性 - 应该保留
        {
            'id': 'exp_popular_effective',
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
            'id': 'exp_old_unused',
            'times_used': 5,
            'effectiveness': 0.7,
            'last_used': datetime.now() - timedelta(days=90)
        },
        # 很少使用 - 应该废弃
        {
            'id': 'exp_rarely_used',
            'times_used': 1,
            'effectiveness': 0.5,
            'last_used': datetime.now() - timedelta(days=45)
        }
    ]

    print("经验状态分析:")
    for r in records:
        record = ExperienceEffectiveness(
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
    """演示统计报告 - 使用真实经验ID"""
    print("\n" + "=" * 70)
    print("演示 5: 统计报告")
    print("=" * 70)

    # 获取真实经验ID
    real_exp_ids = load_real_experience_ids()

    if not real_exp_ids:
        print("⚠️  未找到真实经验数据，请先运行 extraction.py")
        return

    evolver = AutoEvolver()

    # 使用真实经验ID注册并模拟使用
    for i, exp_id in enumerate(real_exp_ids):
        record = evolver.register_experience(exp_id, 0.5 + i * 0.05)

        # 模拟使用
        record.times_used = i + 1
        record.times_succeeded = max(0, i - 1)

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
