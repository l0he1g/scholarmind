"""
经验抽取演示脚本

演示如何使用 LLMExtractor 从论文中抽取研究经验
"""
import asyncio
import sys
from pathlib import Path

# 添加项目根目录到路径
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from scholarmind.config import config
from scholarmind.core.extractor import LLMExtractor


# 模拟论文内容（Chain-of-Thought 论文）
SAMPLE_PAPER = {
    'paper_id': 'wei2022chain',
    'title': 'Chain-of-Thought Prompting Elicits Reasoning in Large Language Models',
    'abstract': '''We explore how generating a chain of thought—a series of intermediate 
    reasoning steps—significantly improves the ability of large language models to perform 
    complex reasoning. Through experiments on arithmetic, commonsense, and symbolic reasoning 
    tasks, we show that chain-of-thought prompting is an emergent ability of model scale 
    that allows sufficiently large language models to perform reasoning tasks that otherwise 
    have flat scaling curves.''',
    
    'introduction': '''Large language models (LLMs) have revolutionized NLP, but they struggle 
    with tasks requiring multi-step reasoning. We propose chain-of-thought prompting, where 
    models generate intermediate reasoning steps before final answers. Our key insight is 
    that breaking down reasoning into explicit steps helps models solve complex problems. 
    We show this approach outperforms standard prompting on arithmetic, commonsense, and 
    symbolic reasoning tasks.''',
    
    'methodology': '''Chain-of-thought prompting augments few-shot prompting with reasoning 
    chains. For each exemplar, we include:
    1. The question
    2. A chain of thought (series of reasoning steps)
    3. The final answer
    
    For example, for math problems:
    Question: Roger has 5 tennis balls. He buys 2 more cans of tennis balls. Each can has 
    3 tennis balls. How many tennis balls does he have now?
    
    Chain of thought: Roger started with 5 balls. 2 cans of 3 tennis balls each is 6 tennis 
    balls. 5 + 6 = 11.
    
    Answer: 11
    
    We use 8 exemplars per task, selected to demonstrate the reasoning pattern clearly.''',
    
    'experiments': '''We evaluate on three task categories:
    
    1. Arithmetic Reasoning:
       - GSM8K (grade school math)
       - SVAMP (math word problems)
       - ASDiv (diverse math problems)
       - AQuA (algebra word problems)
       - MAWPS (math word problem repository)
       
    2. Commonsense Reasoning:
       - CSQA (commonsense QA)
       - StrategyQA (strategy reasoning)
       - Date Understanding
       - Sports Understanding
       - SayCan (robot planning)
       
    3. Symbolic Reasoning:
       - Last Letter Concatenation
       - Coin Flip
       
    Evaluation Metrics:
    - Accuracy for most tasks
    - Exact match for symbolic tasks
    
    Baselines:
    - Standard few-shot prompting
    - Zero-shot prompting
    - Fine-tuning (where applicable)
    
    Models tested: GPT-3 (various sizes), PaLM, LaMDA, GPT-J, etc.''',
    
    'results': '''Key findings:
    - Chain-of-thought prompting significantly improves performance on multi-step reasoning tasks
    - Gains are emergent: only appear with sufficiently large models (>100B parameters)
    - Improvements are largest on complex tasks requiring multiple reasoning steps
    - Standard prompting shows flat scaling curves on reasoning tasks
    
    Example improvements on GSM8K:
    - Standard prompting: 10% accuracy
    - Chain-of-thought prompting: 40% accuracy (GPT-3 175B)''',
    
    'discussion': '''Why does chain-of-thought work?
    1. Decomposition: Breaks multi-step problems into manageable steps
    2. Interpretability: Generated reasoning chains can be inspected
    3. Knowledge activation: May help models activate relevant knowledge
    
    Limitations:
    - Requires manual effort to create exemplars
    - Increases token usage (more expensive)
    - May not help on tasks where reasoning is implicit
    - Quality depends on exemplar quality''',
    
    'limitations': '''Chain-of-thought prompting has several limitations:
    1. Cost: Generating reasoning chains increases token usage and computational cost
    2. Manual effort: Creating high-quality exemplars with reasoning chains requires effort
    3. Task dependence: May not help on tasks where reasoning steps are not easily verbalizable
    4. Exemplar quality: Performance depends on the quality of provided exemplars
    5. Emergent ability: Only works with sufficiently large models (>100B parameters)''',
    
    'related_work': '''Prior work on reasoning in language models includes:
    - Fine-tuning approaches for reasoning tasks
    - Neuro-symbolic methods combining neural networks with symbolic reasoning
    - Scratchpad training for intermediate computation
    - Explicit intermediate reasoning steps (Nye et al., 2021)
    
    Our work differs by:
    - Using prompting rather than fine-tuning
    - Focusing on natural language reasoning rather than formal representations
    - Demonstrating emergent scaling behavior'''
}


async def main():
    """主函数"""
    print("=" * 70)
    print("ScholarMind - 经验抽取演示")
    print("=" * 70)
    
    paper = SAMPLE_PAPER
    
    print(f"\n📄 论文信息:")
    print(f"   标题: {paper['title']}")
    print(f"   ID: {paper['paper_id']}")
    print(f"   摘要长度: {len(paper['abstract'])} 字符")
    
    # 检查 API Key
    extractor_config = config.get_extractor_config()
    llm_config = extractor_config.get('llm', {})
    
    has_key = (
        llm_config.get('anthropic_api_key') or 
        llm_config.get('api_key') or
        llm_config.get('openai_api_key')
    )
    
    if not has_key:
        print("\n⚠️  未检测到 LLM API Key")
        print("   请设置以下环境变量之一:")
        print("   - ANTHROPIC_API_KEY")
        print("   - OPENAI_API_KEY")
        print("\n   示例:")
        print("   export ANTHROPIC_API_KEY='your-api-key'")
        return 1
    
    print(f"\n🔬 开始抽取研究经验...")
    print("   正在调用 LLM 进行抽取（可能需要 30-60 秒）...")
    
    try:
        # 创建抽取器
        extractor = LLMExtractor(extractor_config)
        
        # 执行抽取
        experiences = await extractor.extract(paper)
        
        # 显示结果
        print(f"\n" + "=" * 70)
        print("✅ 经验抽取完成!")
        print("=" * 70)
        
        print(f"\n📊 抽取统计:")
        print(f"   总经验数: {experiences.total_experiences}")
        
        # 方法论
        if experiences.methodology:
            m = experiences.methodology
            print(f"\n📐 研究方法论:")
            print(f"   范式: {m.paradigm}")
            print(f"   方法: {m.method_name}")
            print(f"   描述: {m.description}")
            print(f"   创新点: {m.innovation}")
            print(f"   创新性评分: {m.novelty_score}")
            print(f"   技术组件: {', '.join(m.components[:5])}")
            print(f"   适用领域: {', '.join(m.applicable_domains[:3])}")
            print(f"   选择理由: {m.reasoning[:100]}...")
            
        # 问题分解
        if experiences.problem_decomposition:
            pd = experiences.problem_decomposition
            print(f"\n🧩 问题分解:")
            print(f"   原始问题: {pd.original_problem}")
            print(f"   问题类型: {pd.problem_type}")
            print(f"   分解策略: {pd.decomposition_strategy}")
            print(f"   分解逻辑: {pd.decomposition_logic[:150]}...")
            print(f"   子问题数量: {len(pd.sub_problems)}")
            for sp in pd.sub_problems[:3]:
                print(f"      - {sp.id}: {sp.description[:80]}...")
                
        # 实验设计
        if experiences.experiment_design:
            ed = experiences.experiment_design
            print(f"\n🧪 实验设计:")
            print(f"   实验目标: {', '.join(ed.objectives[:2])}")
            print(f"   数据集: {', '.join(ed.datasets[:5])}")
            print(f"   选择理由: {ed.dataset_selection_reason[:150]}...")
            print(f"   评估指标:")
            for metric in ed.metrics[:3]:
                print(f"      - {metric.name}: {metric.description[:60]}...")
                
        # 失败经验
        if experiences.failures:
            print(f"\n💡 失败经验 ({len(experiences.failures)} 条):")
            for i, f in enumerate(experiences.failures[:2], 1):
                print(f"   {i}. 尝试: {f.attempted_approach[:80]}...")
                print(f"      失败原因: {f.why_failed[:80]}...")
                print(f"      教训: {f.lessons_learned[:80]}...")
                
        # 领域知识
        if experiences.domain_knowledge:
            dk = experiences.domain_knowledge
            print(f"\n📚 领域知识:")
            print(f"   领域: {dk.domain}")
            print(f"   关键概念 ({len(dk.key_concepts)} 个):")
            for c in dk.key_concepts[:3]:
                print(f"      - {c.concept}: {c.definition[:80]}...")
            print(f"   常用工具: {', '.join(dk.common_tools[:5])}")
            
        # 推理模式
        if experiences.reasoning_patterns:
            print(f"\n🧠 推理模式 ({len(experiences.reasoning_patterns)} 个):")
            for i, rp in enumerate(experiences.reasoning_patterns[:2], 1):
                print(f"   {i}. {rp.pattern_name}")
                print(f"      场景: {rp.context[:80]}...")
                print(f"      步骤数: {len(rp.steps)}")
                for step in rp.steps[:2]:
                    print(f"         {step.step_number}. {step.description[:60]}...")
                    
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
