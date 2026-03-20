#!/usr/bin/env python3
"""
ScholarMind 智能论文采集脚本

使用 LLM 进行智能关键词规划、多轮搜索和结果筛选
"""
import argparse
import asyncio
import json
import sys
import os
from pathlib import Path
from datetime import datetime

# 添加项目根目录到路径
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

# 加载环境变量
from dotenv import load_dotenv
load_dotenv(project_root / '.env')

from config import config
from core.intelligent_harvester import IntelligentHarvestManager


def parse_arguments():
    """解析命令行参数"""
    parser = argparse.ArgumentParser(
        description='ScholarMind 智能论文采集工具 - 使用 LLM 理解自然语言需求',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例用法:
  # 自然语言查询
  python intelligent_harvest.py "类似于 deepseek Engram 的最新论文"

  # 英文查询
  python intelligent_harvest.py "Mixture of Experts recent advances"

  # 指定结果数量
  python intelligent_harvest.py "AI for Science 论文" --max-results 20

  # 保存结果
  python intelligent_harvest.py "LLM 推理加速" --output results.json

  # 仅生成搜索策略（不执行采集）
  python intelligent_harvest.py "transformer 架构改进" --plan-only
        """
    )

    parser.add_argument(
        'query',
        type=str,
        help='自然语言研究需求'
    )

    parser.add_argument(
        '--max-results',
        type=int,
        default=30,
        help='最大返回结果数 (默认: 30)'
    )

    parser.add_argument(
        '--max-rounds',
        type=int,
        default=3,
        help='最大搜索轮次 (默认: 3)'
    )

    parser.add_argument(
        '--output',
        type=str,
        help='输出文件路径 (JSON 格式)'
    )

    parser.add_argument(
        '--plan-only',
        action='store_true',
        help='仅生成搜索策略，不执行采集'
    )

    parser.add_argument(
        '--verbose',
        '-v',
        action='store_true',
        help='显示详细过程'
    )

    return parser.parse_args()


def display_banner():
    """显示标题横幅"""
    print("=" * 70)
    print("🎓 ScholarMind 智能论文采集")
    print("   使用 LLM 进行智能规划和筛选")
    print("=" * 70)
    print()


def display_progress(stage: str, message: str, progress: float):
    """显示进度"""
    stages = {
        'planning': '📋',
        'searching': '🔍',
        'ranking': '📊',
        'completed': '✅'
    }
    icon = stages.get(stage, '•')
    bar_length = int(progress / 100 * 30)
    bar = '█' * bar_length + '░' * (30 - bar_length)
    print(f"{icon} [{stage}] {message}".ljust(70) + f" {bar} {int(progress)}%")


def display_results(result, args):
    """显示结果"""
    print("\n" + "=" * 70)
    print("📊 采集结果摘要")
    print("=" * 70)

    print(f"\n查询: {result.user_query}")
    print(f"总发现: {result.total_papers} 篇")
    print(f"返回: {len(result.ranked_papers)} 篇")

    if result.statistics:
        stats = result.statistics
        print(f"\n相关性统计:")
        print(f"  平均相关性: {stats.get('avg_relevance', 0):.2f}")
        print(f"  高相关 (≥0.8): {stats.get('high_quality_count', 0)} 篇")
        print(f"  中相关 (0.5-0.8): {stats.get('medium_quality_count', 0)} 篇")
        print(f"  低相关 (<0.5): {stats.get('low_quality_count', 0)} 篇")

    # 显示 Top 论文
    if result.ranked_papers:
        print(f"\n{'='*70}")
        print(f"🏆 Top {min(10, len(result.ranked_papers))} 论文")
        print('='*70)

        for i, paper in enumerate(result.ranked_papers[:10], 1):
            # 找到对应的相关性评分
            relevance = 0.0
            reasoning = ""
            for score in result.relevance_scores:
                if score.paper_id == paper.paper_id:
                    relevance = score.relevance_score
                    reasoning = score.reasoning
                    break

            # 格式化标题
            title = paper.title[:70] + "..." if len(paper.title) > 70 else paper.title

            # 格式化作者
            if paper.authors:
                authors_str = paper.authors[0].name
                if len(paper.authors) > 1:
                    authors_str += f" +{len(paper.authors)-1}"
            else:
                authors_str = "Unknown"

            # 格式化年份
            year = paper.published_date.year if paper.published_date else "N/A"

            print(f"\n{i}. [{relevance:.2f}] {title}")
            print(f"   👤 {authors_str} | 📅 {year} | ⭐ {paper.quality_score:.2f}")
            if reasoning:
                print(f"   💡 {reasoning[:100]}..." if len(reasoning) > 100 else f"   💡 {reasoning}")


def save_results(result, output_path: str):
    """保存结果到文件"""
    output_file = Path(output_path)
    output_file.parent.mkdir(parents=True, exist_ok=True)

    # 构建可序列化的数据
    data = {
        'query': result.user_query,
        'total_papers': result.total_papers,
        'ranked_papers': [],
        'statistics': result.statistics,
        'summary': result.summary,
        'ranked_at': result.ranked_at.isoformat()
    }

    for paper, score in zip(result.ranked_papers, result.relevance_scores):
        paper_data = {
            'paper_id': paper.paper_id,
            'title': paper.title,
            'authors': [a.model_dump() for a in paper.authors],
            'abstract': paper.abstract,
            'published_date': paper.published_date.isoformat() if paper.published_date else None,
            'url': paper.url,
            'quality_score': paper.quality_score,
            'relevance_score': score.relevance_score,
            'reasoning': score.reasoning,
            'key_contributions': score.key_contributions,
            'suggested_tags': score.suggested_tags
        }
        data['ranked_papers'].append(paper_data)

    # 保存
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

    print(f"\n💾 结果已保存到: {output_file}")


async def main():
    """主函数"""
    args = parse_arguments()

    # 显示横幅
    display_banner()

    print(f"🔍 查询: {args.query}")
    print()

    # 获取配置
    harvester_config = config.get_intelligent_harvester_config()

    # 如果指定了 max_rounds，覆盖配置
    if args.max_rounds:
        harvester_config['max_rounds'] = args.max_rounds

    # 初始化管理器
    try:
        manager = IntelligentHarvestManager(harvester_config)
    except Exception as e:
        print(f"❌ 初始化失败: {e}")
        print("\n请确保已设置 LLM API Key:")
        print("  export ANTHROPIC_API_KEY='your-api-key'")
        print("  # 或")
        print("  export OPENAI_API_KEY='your-api-key'")
        return 1

    # 仅生成策略
    if args.plan_only:
        print("📋 生成搜索策略...\n")
        strategy = await manager.get_search_strategy_only(args.query)

        print(f"分析: {strategy.analysis}")
        print(f"预计难度: {strategy.estimated_difficulty}")
        print(f"预计结果: {strategy.total_estimated_results}")
        print(f"\n搜索轮次 ({len(strategy.rounds)}):")
        for round_config in strategy.rounds:
            print(f"\n  Round {round_config.round_number}:")
            print(f"    关键词: {', '.join(round_config.keywords)}")
            if round_config.alternative_keywords:
                print(f"    备选: {', '.join(round_config.alternative_keywords)}")
            print(f"    领域: {', '.join(round_config.domains) if round_config.domains else 'All'}")
            print(f"    最大结果: {round_config.max_results}")
            print(f"    排序: {round_config.sort_by}")
            print(f"    理由: {round_config.rationale}")
        return 0

    # 执行完整采集
    try:
        result = await manager.intelligent_harvest(
            user_query=args.query,
            max_results=args.max_results,
            progress_callback=display_progress if args.verbose else None
        )

        # 显示结果
        display_results(result, args)

        # 保存结果
        if args.output:
            save_results(result, args.output)

        print("\n" + "=" * 70)
        print("✅ 采集完成!")
        print("=" * 70)

        return 0

    except Exception as e:
        print(f"\n❌ 采集失败: {e}")
        import traceback
        if args.verbose:
            traceback.print_exc()
        return 1


if __name__ == "__main__":
    exit_code = asyncio.run(main())
    sys.exit(exit_code)
