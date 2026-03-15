"""
ScholarMind - Phase 3 演示：经验搜索引擎

演示如何使用向量检索 + 关键词检索搜索研究经验
"""
import asyncio
import sys
from pathlib import Path

# 添加项目根目录到路径
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from scholarmind.config import config
from scholarmind.core.search import ExperienceSearchEngine
from scholarmind.core.extractor.models import ExtractedExperiences, MethodologyExperience


# 模拟已抽取的经验
async def create_sample_index():
    """创建示例索引"""
    
    # 创建搜索引擎
    search_config = {
        'provider': 'tfidf',  # 使用 TF-IDF 作为回退方案，无需 API Key
        'dimension': 512,
        'vector_weight': 0.7,
        'keyword_weight': 0.3
    }
    
    engine = ExperienceSearchEngine(search_config)
    
    # 创建示例经验 1: Chain-of-Thought
    exp1 = ExtractedExperiences(
        paper_id='wei2022chain',
        paper_title='Chain-of-Thought Prompting Elicits Reasoning in Large Language Models',
        methodology=MethodologyExperience(
            paradigm='empirical study',
            method_name='Chain-of-Thought Prompting',
            description='Prompting LLMs to generate intermediate reasoning steps before final answers',
            innovation='Shows that breaking reasoning into explicit steps helps models solve complex multi-step problems',
            novelty_score=0.9,
            components=['few-shot prompting', 'reasoning chains', 'natural language generation'],
            applicable_domains=['natural language processing', 'reasoning', 'question answering'],
            applicable_problem_types=['multi-step reasoning', 'mathematical reasoning', 'commonsense reasoning'],
            assumptions=['model has sufficient capacity (emergent ability)', 'reasoning can be verbalized'],
            limitations=['requires manual exemplar creation', 'increases token usage', 'only works with large models'],
            advantages=['improves reasoning significantly', 'interpretable', 'no training required'],
            disadvantages=['computationally expensive', 'manual effort for exemplars'],
            reasoning='Humans solve complex problems by breaking them into steps; LLMs should benefit from similar explicit reasoning'
        )
    )
    
    # 创建示例经验 2: RAG
    exp2 = ExtractedExperiences(
        paper_id='lewis2020retrieval',
        paper_title='Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks',
        methodology=MethodologyExperience(
            paradigm='hybrid approach',
            method_name='Retrieval-Augmented Generation (RAG)',
            description='Combining parametric knowledge from pre-trained models with non-parametric knowledge from external retrieval',
            innovation='Separates language modeling from knowledge storage, allowing dynamic knowledge updates',
            novelty_score=0.85,
            components=['dense passage retrieval', 'neural text generation', 'knowledge base'],
            applicable_domains=['question answering', 'knowledge-intensive tasks', 'fact verification'],
            applicable_problem_types=['knowledge grounding', 'fact checking', 'open-domain QA'],
            assumptions=['relevant documents can be retrieved', 'retrieval and generation can be jointly optimized'],
            limitations=['retrieval quality affects generation', 'requires large document index', 'latency from retrieval'],
            advantages=['knowledge can be updated without retraining', 'more factual', 'interpretable sources'],
            disadvantages=['retrieval latency', 'index maintenance required'],
            reasoning='Pre-trained models have static knowledge; external retrieval provides dynamic, updatable knowledge'
        )
    )
    
    # 索引经验
    print("🔧 正在创建示例索引...")
    await engine.index_experiences(exp1)
    await engine.index_experiences(exp2)
    
    print(f"✅ 索引创建完成！共 {len(engine.index.experiences)} 条经验")
    
    return engine


async def main():
    """主函数"""
    print("=" * 70)
    print("ScholarMind - Phase 3: 经验搜索引擎演示")
    print("=" * 70)
    print()
    print("💡 本演示展示基于向量检索 + 关键词检索的混合搜索")
    print()
    
    # 创建搜索引擎和示例数据
    engine = await create_sample_index()
    
    # 演示搜索
    queries = [
        "如何提高大模型的推理能力",
        "multi-step reasoning methods",
        "knowledge retrieval techniques",
        "prompt engineering for reasoning"
    ]
    
    for query in queries:
        print(f"\n{'='*70}")
        print(f"🔍 查询: {query}")
        print('='*70)
        
        # 执行搜索
        results = await engine.search(query, top_k=5)
        
        if not results:
            print("   未找到相关经验")
            continue
            
        print(f"\n   找到 {len(results)} 条相关经验:\n")
        
        for i, result in enumerate(results, 1):
            print(f"   {i}. [{result.experience_type.value}] 得分: {result.score:.3f}")
            print(f"      来源: {result.source_paper_title[:60]}...")
            
            # 显示内容摘要
            content = result.content
            if isinstance(content, dict):
                if 'method_name' in content:
                    print(f"      方法: {content['method_name']}")
                if 'description' in content:
                    desc = content['description']
                    if len(desc) > 100:
                        desc = desc[:100] + "..."
                    print(f"      描述: {desc}")
                if 'innovation' in content:
                    inn = content['innovation']
                    if len(inn) > 80:
                        inn = inn[:80] + "..."
                    print(f"      创新: {inn}")
                    
            print()
    
    # 显示统计
    print("=" * 70)
    print("📊 搜索引擎统计")
    print("=" * 70)
    stats = engine.get_stats()
    for key, value in stats.items():
        print(f"   {key}: {value}")
    
    print("\n" + "=" * 70)
    print("演示完成！")
    print("=" * 70)


if __name__ == "__main__":
    asyncio.run(main())
