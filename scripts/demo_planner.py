"""
ScholarMind - Phase 4 演示：研究规划引擎

演示如何基于经验自动生成研究方案
"""
import asyncio
import sys
from pathlib import Path

# 添加项目根目录到路径
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from scholarmind.core.planner import ResearchPlanner, LLMClient


# 示例研究问题
SAMPLE_PROBLEMS = [
    "How can we improve the reasoning ability of large language models on complex multi-step problems?",
    "设计一个能够自动从学术论文中提取研究方法的系统",
    "How to build a retrieval-augmented generation system for knowledge-intensive tasks?",
]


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
    anthropic_key = Path(project_root / '.env').read_text().find('ANTHROPIC_API_KEY') if (project_root / '.env').exists() else -1
    has_key = anthropic_key != -1 or 'ANTHROPIC_API_KEY' in os.environ
    
    if not has_key:
        print("⚠️  未检测到 LLM API Key")
        print("   请设置 ANTHROPIC_API_KEY 或 OPENAI_API_KEY 环境变量")
        return 1
    
    try:
        # 创建 LLM 客户端
        llm_client = LLMClient(provider="anthropic")
        
        # 创建规划引擎（不连接搜索引擎，使用 LLM 知识）
        planner = ResearchPlanner(llm_client, search_engine=None)
        
        # 为每个示例问题生成计划
        for i, problem in enumerate(SAMPLE_PROBLEMS, 1):
            print(f"\n{'='*70}")
            print(f"示例 {i}/{len(SAMPLE_PROBLEMS)}")
            print(f"研究问题: {problem}")
            print('='*70)
            
            try:
                # 生成研究计划
                plan = await planner.create_research_plan(problem)
                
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
    import os
    exit_code = asyncio.run(main())
    sys.exit(exit_code)
