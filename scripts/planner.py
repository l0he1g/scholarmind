"""
ScholarMind - Phase 4 演示：研究规划引擎

演示如何基于经验自动生成研究方案
"""
import asyncio
import json
import os
import sys
from pathlib import Path

# 添加项目根目录到路径
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

# 加载环境变量
from dotenv import load_dotenv
load_dotenv(project_root / '.env')

from core.planner import ResearchPlanner, LLMClient


def generate_problems_from_experiences(data_dir: Path = None):
    """从真实经验数据生成研究问题"""
    if data_dir is None:
        data_dir = project_root / 'data' / 'experiences'

    problems = []
    experience_files = list(data_dir.glob('*.json'))

    print(f"📂 从 {data_dir} 加载经验并生成研究问题...\n")

    for exp_file in experience_files:
        try:
            with open(exp_file, 'r', encoding='utf-8') as f:
                exp_data = json.load(f)

                # 从论文标题和描述生成相关问题
                title = exp_data.get('paper_title', '')
                methodology = exp_data.get('methodology', {})

                # 生成相关问题
                if methodology:
                    method_desc = methodology.get('description', '')
                    innovation = methodology.get('innovation', '')

                    # 基于方法创建研究问题
                    problem = f"Based on '{title}', how can we improve {methodology.get('method_name', 'the proposed method')} for better performance?"

                    problems.append({
                        'problem': problem,
                        'source_paper': title,
                        'source_id': exp_data.get('paper_id', '')
                    })

                    print(f"   ✓ 从 {title[:50]}... 生成问题")

        except Exception as e:
            print(f"   ✗ 处理失败 {exp_file.name}: {e}")

    return problems


async def main():
    """主函数"""
    print("=" * 70)
    print("ScholarMind - Phase 4: 研究规划引擎演示")
    print("=" * 70)
    print()
    print("💡 本演示展示基于经验的研究规划自动生成")
    print("   流程: 问题分析 → 经验检索 → 策略生成 → 路径规划")
    print()

    # 检查 API Key
    has_key = os.environ.get('ANTHROPIC_API_KEY') or os.environ.get('OPENAI_API_KEY')

    if not has_key:
        env_file = project_root / '.env'
        if env_file.exists():
            env_content = env_file.read_text()
            has_key = 'ANTHROPIC_API_KEY' in env_content or 'OPENAI_API_KEY' in env_content

    if not has_key:
        print("⚠️  未检测到 LLM API Key")
        print("   请设置 ANTHROPIC_API_KEY 或 OPENAI_API_KEY 环境变量")
        return 1

    try:
        # 创建 LLM 客户端
        llm_client = LLMClient(provider="anthropic")

        # 创建规划引擎（不连接搜索引擎，使用 LLM 知识）
        planner = ResearchPlanner(llm_client, search_engine=None)

        # 从真实经验生成研究问题
        problems_data = generate_problems_from_experiences()

        if not problems_data:
            print("\n⚠️  未找到经验数据，使用默认问题")
            problems_data = [
                {'problem': "How can we improve the reasoning ability of large language models on complex multi-step problems?", 'source_paper': "Default", 'source_id': ""}
            ]

        # 为每个问题生成计划
        for i, prob_data in enumerate(problems_data[:3], 1):  # 限制最多3个
            problem = prob_data['problem']
            source = prob_data.get('source_paper', 'Unknown')

            print(f"\n{'='*70}")
            print(f"示例 {i}/{min(len(problems_data), 3)}")
            print(f"来源论文: {source}")
            print(f"研究问题: {problem}")
            print('='*70)

            try:
                # 生成研究计划
                plan = await planner.create_research_plan(problem)

                # 保存计划到文件
                plans_dir = project_root / 'data' / 'plans'
                plans_dir.mkdir(parents=True, exist_ok=True)

                # 使用 plan_id 作为文件名
                plan_file = plans_dir / f"{plan.plan_id}.json"
                plan_file.write_text(plan.model_dump_json(indent=2), encoding='utf-8')
                print(f"\n💾 计划已保存到: {plan_file}")

                # 显示摘要
                summary = planner.format_plan_summary(plan)
                print(summary)

            except Exception as e:
                print(f"\n❌ 生成计划失败: {e}")
                import traceback
                traceback.print_exc()
                continue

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
