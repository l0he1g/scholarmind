"""
ScholarMind - Phase 3 演示：经验搜索引擎

演示如何使用向量检索 + 关键词检索搜索研究经验
"""
import asyncio
import json
import sys
from pathlib import Path

# 添加项目根目录到路径
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from config import config
from core.search import ExperienceSearchEngine


def load_experiences_from_data(data_dir: Path = None):
    """从 data/experiences 目录加载真实经验数据"""
    if data_dir is None:
        data_dir = project_root / 'data' / 'experiences'

    experiences = []
    experience_files = list(data_dir.glob('*.json'))

    print(f"📂 从 {data_dir} 加载经验数据...")
    print(f"   找到 {len(experience_files)} 个经验文件\n")

    for exp_file in experience_files:
        try:
            with open(exp_file, 'r', encoding='utf-8') as f:
                exp_data = json.load(f)
                experiences.append(exp_data)
                print(f"   ✓ 已加载: {exp_data['paper_id']} - {exp_data['paper_title'][:50]}...")
        except Exception as e:
            print(f"   ✗ 加载失败 {exp_file.name}: {e}")

    return experiences


async def create_index_from_real_data():
    """从真实数据创建索引"""

    # 检查是否有可用的嵌入 API
    import os
    has_openai_key = os.environ.get('OPENAI_API_KEY') or os.environ.get('OPENAI_API_KEY')

    # 从配置文件加载搜索配置
    search_config_from_file = config.get_search_config()

    # 如果没有 API key，使用 TF-IDF
    if not has_openai_key or not search_config_from_file.get('embedding', {}).get('api_key'):
        print("⚠️  未检测到嵌入 API Key，使用 TF-IDF 模式（无需 API）")
        search_config = {
            'embedding': {
                'provider': 'tfidf',
                'dimension': 512
            },
            'vector_weight': 0.3,  # TF-IDF 主要依赖关键词
            'keyword_weight': 0.7
        }
    else:
        # 使用配置文件中的设置
        search_config = search_config_from_file

    print(f"🔧 搜索配置:")
    print(f"   - Provider: {search_config.get('embedding', {}).get('provider', 'tfidf')}")
    print(f"   - Dimension: {search_config.get('embedding', {}).get('dimension', 512)}")
    print(f"   - Weights: vector={search_config.get('vector_weight', 0.7)}, keyword={search_config.get('keyword_weight', 0.3)}")
    print()

    engine = ExperienceSearchEngine(search_config)

    # 加载真实经验数据
    experiences_data = load_experiences_from_data()

    if not experiences_data:
        print("⚠️  未找到经验数据，请先运行 extraction.py 抽取经验")
        return None

    # 索引经验
    print(f"\n🔧 正在创建索引，共 {len(experiences_data)} 条经验...")

    for exp_data in experiences_data:
        try:
            # 将字典数据转换为 ExtractedExperiences 对象
            from core.extractor.models import ExtractedExperiences
            exp = ExtractedExperiences(**exp_data)
            await engine.index_experiences(exp)
        except Exception as e:
            print(f"   ✗ 索引失败 {exp_data.get('paper_id', 'unknown')}: {e}")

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
    
    # 创建搜索引擎并从真实数据加载
    engine = await create_index_from_real_data()
    if engine is None:
        return 1
    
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
