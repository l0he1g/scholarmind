"""
ScholarMind - 经验自进化 Deep Research Agent

主入口文件
"""
import asyncio
import sys
from pathlib import Path
from datetime import datetime

from loguru import logger

# 添加项目根目录到路径
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from config import config
from core.harvester import HarvestManager, ResearchQuery
from core.extractor import ExtractionManager, ExtractedExperiences


# 配置日志
logger.remove()
logger.add(
    sys.stdout,
    level=config.get('logging.level', 'INFO'),
    format=config.get('logging.format')
)
logger.add(
    config.get('logging.file', 'logs/scholarmind.log'),
    rotation=config.get('logging.rotation', '10 MB'),
    level=config.get('logging.level', 'INFO')
)


async def demo_harvest():
    """
    演示论文采集功能
    """
    print("=" * 60)
    print("ScholarMind - 论文采集演示")
    print("=" * 60)
    
    # 创建查询
    query = ResearchQuery(
        keywords=["large language model", "reasoning"],
        domains=["cs.AI", "cs.CL", "cs.LG"],
        max_results=20,
        sort_by="citation_count"
    )
    
    print(f"\n📚 查询条件:")
    print(f"   关键词: {', '.join(query.keywords)}")
    print(f"   领域: {', '.join(query.domains)}")
    print(f"   最大结果: {query.max_results}")
    print(f"   排序: {query.sort_by}")
    
    # 初始化采集管理器
    harvester_config = config.get_harvester_config()
    manager = HarvestManager(harvester_config)
    
    # 执行采集
    print("\n🔍 开始采集论文...")
    result = await manager.harvest(query)
    
    # 显示结果
    print(f"\n✅ 采集完成!")
    print(f"   总计发现: {result.total_found} 篇论文")
    print(f"   有效采集: {len(result.papers)} 篇论文")
    print(f"   数据源分布:")
    for source, count in result.source_distribution.items():
        print(f"      - {source}: {count} 篇")
        
    print(f"\n📖 前10篇高质量论文:")
    print("-" * 60)
    
    for i, paper in enumerate(result.papers[:10], 1):
        print(f"\n{i}. {paper.title}")
        print(f"   作者: {', '.join([a.name for a in paper.authors[:3]])}")
        if len(paper.authors) > 3:
            print(f"      等 {len(paper.authors) - 3} 位作者")
        print(f"   引用数: {paper.citation_count} | 质量分: {paper.quality_score:.2f}")
        print(f"   来源: {paper.source.value}")
        if paper.published_date:
            print(f"   发表时间: {paper.published_date.year}")
            
    print("\n" + "=" * 60)
    print("演示完成！论文元数据已保存到 data/papers/metadata.json")
    print("=" * 60)
    
    return result  # 返回结果供后续使用


async def demo_extraction():
    """
    演示经验抽取功能
    
    注意：此演示需要一个示例论文内容
    """
    print("\n" + "=" * 60)
    print("ScholarMind - 经验抽取演示")
    print("=" * 60)
    
    # 示例：模拟一篇论文的内容（实际应用中会解析PDF）
    sample_paper = {
        'paper_id': 'demo_paper_001',
        'title': 'Chain-of-Thought Prompting Elicits Reasoning in Large Language Models',
        'abstract': '''We explore how generating a chain of thought—a series of intermediate 
        reasoning steps—significantly improves the ability of large language models to perform 
        complex reasoning. Through experiments on arithmetic, commonsense, and symbolic reasoning 
        tasks, we show that chain-of-thought prompting outperforms standard prompting.''',
        'introduction': '''Large language models (LLMs) have achieved impressive performance 
        on various NLP tasks. However, they often struggle with tasks requiring multi-step 
        reasoning. We propose chain-of-thought prompting, where LLMs are prompted to generate 
        intermediate reasoning steps before giving the final answer. This mimics how humans 
        solve complex problems by breaking them down into steps.''',
        'methodology': '''Our method involves prompting the language model with exemplars that 
        include step-by-step reasoning chains. For example, for a math problem, we show the model 
        how to solve similar problems by writing out the reasoning steps explicitly. 
        We use few-shot prompting with 8 examples per task. The key insight is that breaking 
        down the reasoning process helps the model solve problems that require multiple steps.''',
        'experiments': '''We evaluate on three types of reasoning tasks: (1) Arithmetic reasoning 
        using GSM8K and other math word problem datasets, (2) Commonsense reasoning using 
        StrategyQA and Date Understanding, and (3) Symbolic reasoning using Last Letter 
        Concatenation and Coin Flip tasks. We compare against standard few-shot prompting 
        and other baselines. Results show that chain-of-thought prompting significantly 
        improves performance, especially on complex multi-step problems.''',
        'limitations': '''Chain-of-thought prompting requires more tokens per example, 
        increasing computational cost. It also requires manual effort to create exemplars 
        with reasoning chains. The method may not work well for tasks where the reasoning 
        steps are not easily verbalizable. Additionally, the quality of reasoning chains 
        depends on the exemplars provided.''',
        'related_work': '''Prior work on prompting includes few-shot learning and zero-shot 
        prompting. Our work is related to work on explicit reasoning and intermediate steps, 
        including scratchpads and show-your-work approaches. We differ by using natural 
        language reasoning chains rather than formal representations.'''
    }
    
    print(f"\n📄 示例论文:")
    print(f"   标题: {sample_paper['title']}")
    print(f"   ID: {sample_paper['paper_id']}")
    
    # 检查是否有 API Key
    extractor_config = config.get_extractor_config()
    llm_config = extractor_config.get('llm', {})
    
    has_anthropic = llm_config.get('anthropic_api_key') or llm_config.get('api_key')
    has_openai = llm_config.get('openai_api_key')
    
    if not (has_anthropic or has_openai):
        print("\n⚠️  未检测到 LLM API Key")
        print("   请设置 ANTHROPIC_API_KEY 或 OPENAI_API_KEY 环境变量")
        print("   跳过经验抽取演示")
        return
    
    print(f"\n🔬 开始抽取研究经验...")
    print("   （这可能需要一些时间，取决于LLM响应速度）")
    
    try:
        # 初始化抽取管理器
        manager = ExtractionManager(extractor_config)
        
        # 执行抽取
        experiences = await manager.extract_from_paper(sample_paper)
        
        # 显示结果
        print(f"\n✅ 经验抽取完成!")
        print(f"   抽取到 {experiences.total_experiences} 条经验")
        
        if experiences.methodology:
            print(f"\n📐 研究方法论:")
            print(f"   范式: {experiences.methodology.paradigm}")
            print(f"   核心方法: {experiences.methodology.method_name}")
            print(f"   创新点: {experiences.methodology.innovation[:100]}...")
            
        if experiences.problem_decomposition:
            print(f"\n🧩 问题分解:")
            print(f"   原始问题: {experiences.problem_decomposition.original_problem[:100]}...")
            print(f"   分解策略: {experiences.problem_decomposition.decomposition_strategy}")
            print(f"   子问题数: {len(experiences.problem_decomposition.sub_problems)}")
            
        if experiences.experiment_design:
            print(f"\n🧪 实验设计:")
            print(f"   目标: {', '.join(experiences.experiment_design.objectives[:2])}")
            print(f"   数据集: {', '.join(experiences.experiment_design.datasets[:3])}")
            print(f"   评估指标: {len(experiences.experiment_design.metrics)} 个")
            
        if experiences.failures:
            print(f"\n💡 失败经验:")
            print(f"   共 {len(experiences.failures)} 条")
            for i, failure in enumerate(experiences.failures[:2], 1):
                print(f"   {i}. {failure.attempted_approach[:80]}...")
                print(f"      教训: {failure.lessons_learned[:80]}...")
                
        print("\n" + "=" * 60)
        print("经验已保存到 data/experiences/ 目录")
        print("=" * 60)
        
    except Exception as e:
        logger.error(f"Extraction failed: {e}")
        print(f"\n❌ 抽取失败: {e}")


async def main():
    """
    主函数
    """
    try:
        # Phase 1: 论文采集
        harvest_result = await demo_harvest()
        
        # Phase 2: 经验抽取（需要API Key）
        await demo_extraction()
        
    except Exception as e:
        logger.error(f"Error in main: {e}")
        raise


if __name__ == "__main__":
    # 创建日志目录
    Path("logs").mkdir(exist_ok=True)
    
    # 运行主函数
    asyncio.run(main())
