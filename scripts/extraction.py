"""
经验抽取演示脚本

演示如何使用 LLMExtractor 从论文中抽取研究经验
"""
import asyncio
import json
import sys
from pathlib import Path

# 添加项目根目录到路径
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from scholarmind.config import config
from scholarmind.core.extractor import LLMExtractor


def load_real_paper_metadata(data_dir: Path = None):
    """从 data/papers 目录加载真实论文元数据"""
    if data_dir is None:
        data_dir = project_root / 'data' / 'papers'

    metadata_file = data_dir / 'metadata.json'

    if not metadata_file.exists():
        return None

    with open(metadata_file, 'r', encoding='utf-8') as f:
        metadata = json.load(f)

    return metadata


def select_paper_for_extraction(metadata: dict = None):
    """选择一篇论文进行抽取"""
    if metadata is None:
        metadata = load_real_paper_metadata()

    if not metadata:
        return None

    # 选择第一篇未处理的论文
    for paper_id, paper_data in metadata.items():
        if not paper_data.get('is_processed', False):
            return paper_data

    # 如果所有论文都已处理，返回第一篇
    first_paper_id = next(iter(metadata))
    return metadata[first_paper_id]


def prepare_paper_data(paper_metadata: dict):
    """将论文元数据转换为抽取器所需的格式"""
    paper_id = paper_metadata['paper_id']
    title = paper_metadata['title']
    abstract = paper_metadata.get('abstract', '')

    # 构造论文数据字典
    paper = {
        'paper_id': paper_id,
        'title': title,
        'abstract': abstract,
        'url': paper_metadata.get('url', ''),
        'pdf_url': paper_metadata.get('pdf_url', ''),
        # 如果有完整内容，可以添加更多字段
        'introduction': paper_metadata.get('introduction', ''),
        'methodology': paper_metadata.get('methodology', ''),
        'experiments': paper_metadata.get('experiments', ''),
        'results': paper_metadata.get('results', ''),
        'discussion': paper_metadata.get('discussion', ''),
        'limitations': paper_metadata.get('limitations', ''),
        'related_work': paper_metadata.get('related_work', ''),
    }

    return paper


async def main():
    """主函数"""
    print("=" * 70)
    print("ScholarMind - 经验抽取演示")
    print("=" * 70)

    # 加载真实论文元数据
    print("\n📂 正在加载论文元数据...")
    metadata = load_real_paper_metadata()

    if not metadata:
        print("\n⚠️  未找到论文元数据")
        print("   请确保 data/papers/metadata.json 文件存在")
        return 1

    print(f"   ✓ 找到 {len(metadata)} 篇论文")

    # 选择论文
    paper_metadata = select_paper_for_extraction(metadata)

    if not paper_metadata:
        print("\n⚠️  未找到可用论文")
        return 1

    # 准备论文数据
    paper = prepare_paper_data(paper_metadata)

    print(f"\n📄 论文信息:")
    print(f"   标题: {paper['title']}")
    print(f"   ID: {paper['paper_id']}")
    print(f"   摘要长度: {len(paper.get('abstract', ''))} 字符")
    if paper.get('url'):
        print(f"   链接: {paper['url']}")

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

        # 保存抽取结果
        output_dir = project_root / 'data' / 'experiences'
        output_dir.mkdir(parents=True, exist_ok=True)

        output_file = output_dir / f"{paper['paper_id']}.json"
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write(experiences.model_dump_json(indent=2, ensure_ascii=False))

        print(f"\n💾 抽取结果已保存到: {output_file}")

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
