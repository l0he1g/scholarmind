# ScholarMind - 经验自进化 Deep Research Agent

一个能够从海量学术论文中自主学习研究经验，并基于此进行智能化研究规划的 AI Agent。

## 🎯 项目愿景

让 AI 具备"站在巨人肩膀上"的能力：
- 📚 从论文中抽取人类专家的研究方法论
- 🔍 构建可检索的研究经验搜索引擎
- 🔬 基于经验智能规划研究路径
- 🔄 通过实践反馈持续自我进化

## 🏗️ 系统架构

```
┌─────────────────────────────────────────────────────────────┐
│                     ScholarMind                             │
├─────────────────────────────────────────────────────────────┤
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐      │
│  │ 论文采集层   │→ │ 经验抽取层   │→ │ 经验存储层   │      │
│  │ PaperHarvester│  │ InsightMiner │  │ ExpStorage   │      │
│  └──────────────┘  └──────────────┘  └──────────────┘      │
│           ↓                ↓                ↓               │
│  ┌────────────────────────────────────────────────────────┐ │
│  │              经验搜索引擎 (ExperienceSearch)           │ │
│  │  • 向量检索  • 关键词检索  • 混合搜索                   │ │
│  └────────────────────────────────────────────────────────┘ │
│                           ↓                                 │
│  ┌────────────────────────────────────────────────────────┐ │
│  │              研究规划引擎 (ResearchPlanner)            │ │
│  │  • 问题理解  • 策略选择  • 路径规划  • 资源分配         │ │
│  └────────────────────────────────────────────────────────┘ │
│                           ↓                                 │
│  ┌────────────────────────────────────────────────────────┐ │
│  │              自学习与进化系统 (AutoEvolver)            │ │
│  │  • 效果评估  • 经验更新  • 知识合并  • 遗忘机制         │ │
│  └────────────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────────┘
```

## 📁 项目结构

```
scholarmind/
├── config/                     # 配置文件
│   ├── __init__.py            # 配置加载器
│   └── settings.yaml          # 主配置
│
├── core/                       # 核心模块
│   ├── harvester/             # 论文采集 ⭐ Phase 1 完成
│   │   ├── __init__.py
│   │   ├── models.py          # 数据模型
│   │   ├── base.py            # 采集器基类
│   │   ├── arxiv_source.py    # arXiv 采集器
│   │   ├── semantic_scholar_source.py
│   │   └── manager.py         # 采集管理器
│   │
│   ├── extractor/             # 经验抽取 ⭐ Phase 2 完成
│   │   ├── __init__.py
│   │   ├── models.py          # 经验数据模型
│   │   ├── base.py            # 抽取器基类
│   │   ├── prompts.py         # LLM Prompts
│   │   ├── llm_extractor.py   # LLM 经验抽取器
│   │   └── manager.py         # 抽取管理器
│   │
│   ├── search/                # 经验搜索引擎 ⭐ Phase 3 完成
│   │   ├── __init__.py
│   │   └── engine.py          # 向量+关键词混合搜索引擎
│   │
│   ├── planner/               # 研究规划引擎 ⭐ Phase 4 完成
│   │   ├── __init__.py
│   │   ├── models.py          # 规划数据模型
│   │   ├── llm_client.py      # LLM 客户端
│   │   ├── problem_analyzer.py # 问题分析
│   │   ├── strategy_generator.py # 策略生成
│   │   ├── path_planner.py    # 路径规划
│   │   └── engine.py          # 规划引擎主入口
│   │
│   └── evolver/               # 自学习进化系统 ⭐ Phase 5 完成
│       ├── __init__.py
│       ├── models.py          # 进化数据模型
│       ├── engine.py          # 自学习引擎主入口
│       ├── effectiveness_evaluator.py  # 效果评估
│       ├── knowledge_merger.py         # 知识合并
│       └── forgetting_mechanism.py     # 遗忘机制
│
├── data/                      # 数据存储
│   ├── papers/               # 论文元数据
│   ├── experiences/          # 抽取的经验
│   └── graphs/              # 知识图谱数据
│
├── utils/                    # 工具函数
├── scripts/                  # 脚本工具
│   └── demo_extraction.py   # 经验抽取演示
├── main.py                   # 主入口
├── requirements.txt          # 依赖
└── README.md                # 说明文档
```

## 🚀 快速开始

### 1. 安装依赖

```bash
# 克隆项目
git clone <repository-url>
cd scholarmind

# 创建虚拟环境
python -m venv venv
source venv/bin/activate  # Linux/Mac
# 或 venv\Scripts\activate  # Windows

# 安装依赖
pip install -r requirements.txt
```

### 2. 配置环境变量

```bash
# 创建 .env 文件
cp .env.example .env

# 编辑 .env 文件，填入 API Keys
S2_API_KEY=your_semantic_scholar_api_key          # 可选
ANTHROPIC_API_KEY=your_anthropic_api_key          # 推荐
OPENAI_API_KEY=your_openai_api_key                # 可选
```

### 3. 运行演示

**Phase 1 - 论文采集演示：**
```bash
python main.py
```

**Phase 2 - 经验抽取演示：**
```bash
python scripts/demo_extraction.py
```

**Phase 3 - 经验搜索演示：**
```bash
python scripts/demo_search.py
```

**Phase 4 - 研究规划演示：**
```bash
python scripts/demo_planner.py
```

**Phase 5 - 自学习演示：**
```bash
python scripts/demo_evolver.py
```

## 📊 Phase 1: 论文采集（已完成 ✅）

### 支持的数据源

| 数据源 | 状态 | 说明 |
|--------|------|------|
| arXiv | ✅ | CS/AI/Math 领域论文 |
| Semantic Scholar | ✅ | 丰富的引用数据 |
| PubMed | 🚧 | 生物医学领域（待扩展）|
| PDF 上传 | 🚧 | 本地论文解析（待扩展）|

### 采集特性

- ✅ 多源并发采集（异步）
- ✅ 智能去重（ID+标题相似度）
- ✅ 质量过滤（引用数、年份、评分）
- ✅ 增量更新
- ✅ 持久化存储（JSON）

### 使用示例

```python
import asyncio
from scholarmind import HarvestManager, ResearchQuery

async def main():
    # 创建查询
    query = ResearchQuery(
        keywords=["large language model", "reasoning"],
        domains=["cs.AI", "cs.CL"],
        max_results=50
    )
    
    # 初始化采集器
    manager = HarvestManager(config)
    
    # 执行采集
    result = await manager.harvest(query)
    
    print(f"采集到 {len(result.papers)} 篇论文")
    for paper in result.papers[:5]:
        print(f"  - {paper.title} (引用: {paper.citation_count})")
    
asyncio.run(main())
```

## 🧠 Phase 2: 经验抽取（已完成 ✅）

### 抽取维度

| 维度 | 内容 | 用途 |
|------|------|------|
| **研究方法论** | 方法名称、创新点、技术组件、适用场景 | 方法推荐 |
| **问题分解** | 问题拆解策略、子问题依赖关系 | 复杂问题规划 |
| **实验设计** | 数据集选择、评估指标、基线方法 | 实验方案设计 |
| **失败经验** | 失败的尝试、原因分析、教训 | 避坑指南 |
| **领域知识** | 关键概念、定理、工具、最佳实践 | 知识库构建 |
| **推理模式** | 思维链条、关键洞察 | 思维训练 |

### 核心 Prompt 设计

经验抽取使用精心设计的 Prompt，确保结构化输出：

```python
# 方法论抽取 Prompt 示例
METHODOLOGY_EXTRACTION_PROMPT = """
请分析论文的方法章节，提取以下信息：
- paradigm: 研究范式
- method_name: 核心方法名称
- innovation: 创新点
- components: 技术组件
- applicable_domains: 适用领域
- reasoning: 选择该方法的理由

以 JSON 格式返回...
"""
```

### 使用示例

```python
import asyncio
from scholarmind import ExtractionManager

# 论文内容（实际应用中从PDF解析）
paper_content = {
    'paper_id': 'paper_001',
    'title': 'Chain-of-Thought Prompting...',
    'abstract': '...',
    'methodology': '...',
    'experiments': '...',
    'limitations': '...'
}

async def main():
    # 初始化抽取管理器
    manager = ExtractionManager(config)
    
    # 抽取经验
    experiences = await manager.extract_from_paper(paper_content)
    
    # 查看结果
    if experiences.methodology:
        print(f"方法: {experiences.methodology.method_name}")
        print(f"创新: {experiences.methodology.innovation}")
    
    if experiences.problem_decomposition:
        print(f"子问题数: {len(experiences.problem_decomposition.sub_problems)}")

asyncio.run(main())
```

## 🔍 Phase 3: 经验搜索引擎（已完成 ✅）

轻量级搜索引擎，无需知识图谱，基于向量检索 + 关键词检索。

### 搜索方式

| 方式 | 原理 | 适用场景 |
|------|------|---------|
| **向量检索** | 语义相似度（余弦相似度） | 概念匹配、语义搜索 |
| **关键词检索** | 倒排索引 + TF-IDF | 精确匹配、术语搜索 |
| **混合搜索** | 加权组合以上两种 | 综合场景 |

### 架构特点

- ✅ **无需外部依赖**：FAISS 可选，可使用纯 numpy 实现
- ✅ **多种嵌入方式**：OpenAI API / 本地模型 / TF-IDF 回退
- ✅ **轻量级存储**：Pickle 序列化，无需数据库
- ✅ **高效检索**：FAISS 加速（如果可用）

### 使用示例

```python
import asyncio
from scholarmind import ExperienceSearchEngine

async def main():
    # 创建搜索引擎
    search_config = {
        'provider': 'openai',
        'dimension': 1536,
        'vector_weight': 0.7,
        'keyword_weight': 0.3
    }
    engine = ExperienceSearchEngine(search_config)
    
    # 索引经验（从抽取模块获取）
    await engine.index_experiences(experiences)
    
    # 搜索
    results = await engine.search(
        query="multi-step reasoning methods",
        top_k=5
    )
    
    # 查看结果
    for result in results:
        print(f"{result.experience_type.value}: {result.score:.3f}")
        print(f"  来源: {result.source_paper_title}")
        print(f"  内容: {result.content['method_name']}")

asyncio.run(main())
```

### 配置说明

```yaml
search:
  embedding:
    provider: "openai"      # openai / local / tfidf
    model: "text-embedding-3-small"
    dimension: 1536
    
  vector_weight: 0.7        # 向量搜索权重
  keyword_weight: 0.3       # 关键词搜索权重
  
  retrieval:
    top_k: 10               # 默认返回结果数
    min_score: 0.3          # 最低相似度阈值
```

## 🎯 Phase 4: 研究规划引擎（已完成 ✅）

基于问题分析 + 经验检索，自动生成完整的研究方案。

### 规划流程

```
研究问题 → 问题分析 → 经验检索 → 策略生成 → 路径规划 → 执行计划
```

### 核心组件

| 组件 | 功能 |
|------|------|
| **ProblemAnalyzer** | 分析研究问题类型、领域、难度 |
| **StrategyGenerator** | 基于经验生成策略建议 |
| **PathPlanner** | 将策略转化为具体执行计划 |

### 输出内容

- **策略建议**：3种可选研究策略 + 推荐理由
- **阶段划分**：问题分析 → 文献调研 → 方法设计 → 实验 → 评估 → 撰写
- **任务清单**：每个阶段的具体任务、依赖、工时估计
- **里程碑**：关键节点和交付物
- **资源需求**：GPU/CPU小时、存储、数据集、技能要求
- **风险评估**：潜在风险 + 缓解策略

### 使用示例

```python
import asyncio
from scholarmind import ResearchPlanner, LLMClient

async def main():
    # 创建 LLM 客户端
    llm_client = LLMClient(provider="anthropic")
    
    # 创建规划引擎
    planner = ResearchPlanner(llm_client)
    
    # 输入研究问题
    problem = "如何提高大模型在复杂推理任务上的表现？"
    
    # 生成研究计划
    plan = await planner.create_research_plan(problem)
    
    # 查看结果
    print(f"选定策略: {plan.selected_strategy.strategy_name}")
    print(f"预估周期: {plan.estimated_duration_days} 天")
    print(f"任务总数: {sum(len(tasks) for tasks in plan.phases.values())}")
    
    # 打印详细摘要
    print(planner.format_plan_summary(plan))

asyncio.run(main())
```

## 🔄 Phase 5: 自学习进化系统（已完成 ✅）

实现经验的效果评估、知识合并、遗忘机制，形成自学习闭环。

### 自学习闭环

```
执行计划 → 收集反馈 → 效果评估 → 更新权重 → 合并知识 → 遗忘过时 → 优化经验库
```

### 核心组件

| 组件 | 功能 |
|------|------|
| **EffectivenessEvaluator** | 评估经验执行效果 |
| **KnowledgeMerger** | 检测并合并相似经验 |
| **ForgettingMechanism** | 时间衰减、清理过时经验 |
| **AutoEvolver** | 编排整个自学习流程 |

### 效果评估

```python
from scholarmind import AutoEvolver

evolver = AutoEvolver()

# 记录执行反馈
feedback = await evolver.record_feedback(
    plan_id='plan_001',
    outcome_status='success',  # success/partial/failure
    effectiveness_score=0.85,
    what_worked='思维链方法效果很好',
    what_failed=None,
    suggestions=['尝试更长的推理链']
)

# 评估器自动更新经验权重
# 使用移动平均：new = (1-α)*old + α*new
```

### 知识合并

- **相似度检测**：基于向量 + 文本相似度
- **冲突检测**：识别矛盾的经验
- **智能合并**：保留独特见解，综合互补经验

### 遗忘机制

**时间衰减**：
```
relevance_score = relevance × decay_factor^(days/decay_interval)
```

**清理策略**：
- 有效性低于阈值
- 长期未使用
- 失败率过高
- 相关性评分过低

### 使用示例

```python
import asyncio
from scholarmind import AutoEvolver

async def main():
    # 创建进化引擎
    config = {
        'learning_rate': 0.1,
        'decay_factor': 0.95,
        'auto_evolution_enabled': True,
        'evolution_trigger_threshold': 10
    }
    evolver = AutoEvolver(config)
    
    # 注册经验
    evolver.register_experience('exp_chain_of_thought', 0.7)
    
    # 持续记录反馈
    for feedback_data in user_feedbacks:
        await evolver.record_feedback(**feedback_data)
    
    # 当反馈达到阈值，自动触发学习周期
    # 或手动触发
    results = await evolver.run_learning_cycle(
        experiences=all_experiences,
        embeddings=experience_embeddings
    )
    
    # 查看学习统计
    print(evolver.export_learning_report())

asyncio.run(main())
```

## 🛠️ 开发路线图

### Phase 1: 基础采集 ✅ 已完成
- [x] 项目脚手架搭建
- [x] arXiv 采集器（支持关键词、分类、时间范围）
- [x] Semantic Scholar 采集器（丰富的引用数据）
- [x] 采集管理器（多源并发、去重、过滤）
- [ ] PubMed 采集器（扩展）
- [ ] PDF 解析器（扩展）

### Phase 2: 经验抽取 ✅ 已完成
- [x] LLM 经验抽取模块（支持 Anthropic/OpenAI）
- [x] 研究方法论抽取（Prompt 设计）
- [x] 问题分解模式抽取
- [x] 实验设计模式抽取
- [x] 失败经验抽取
- [x] 领域知识抽取
- [x] 推理模式抽取
- [x] 批量抽取管理器
- [ ] 向量嵌入生成（扩展到 Phase 3）

### Phase 3: 经验搜索引擎 ✅ 已完成
- [x] 向量嵌入生成器（支持 OpenAI / 本地模型 / TF-IDF）
- [x] 向量检索（FAISS / numpy）
- [x] 关键词检索（倒排索引）
- [x] 混合搜索（加权组合）
- [x] 经验索引管理
- [ ] 与抽取模块集成（Pipeline）

### Phase 4: 研究规划引擎 ✅ 已完成
- [x] 问题分析模块（问题类型、领域、难度评估）
- [x] 策略生成模块（基于经验生成策略建议）
- [x] 路径规划模块（阶段划分、任务分解、里程碑）
- [x] 资源需求估算（GPU/CPU、存储、技能）
- [x] 风险评估与缓解策略
- [ ] 可视化界面（可选扩展）

### Phase 5: 自学习进化系统 ✅ 已完成
- [x] 效果评估系统（移动平均、成功率统计）
- [x] 经验更新机制（权重调整、置信度计算）
- [x] 知识合并算法（相似度检测、冲突处理）
- [x] 遗忘机制（时间衰减、低有效性清理）
- [x] 学习周期编排
- [x] 统计报告生成

## 🔧 配置说明

编辑 `config/settings.yaml` 自定义配置：

```yaml
# 采集配置
harvester:
  arxiv:
    max_results_per_query: 100
    delay_between_requests: 3
    categories:
      - "cs.AI"
      - "cs.CL"
      
  semantic_scholar:
    enabled: true
    
  quality_filter:
    min_citation_count: 5
    min_year: 2020

# 经验抽取配置
extractor:
  llm:
    provider: "anthropic"  # 或 "openai"
    model: "claude-3-5-sonnet-20241022"
    temperature: 0.2
    max_tokens: 4096
    
  dimensions:
    - "methodology"
    - "problem_decomposition"
    - "experiment_design"
    - "limitations"
```

## 📝 完整使用流程

```python
import asyncio
from scholarmind import (
    HarvestManager, 
    ResearchQuery,
    ExtractionManager
)

async def research_workflow():
    # Step 1: 采集相关论文
    query = ResearchQuery(
        keywords=["chain of thought", "reasoning"],
        max_results=10
    )
    
    harvester = HarvestManager(config)
    result = await harvester.harvest(query)
    
    # Step 2: 抽取研究经验
    extractor = ExtractionManager(config)
    
    for paper in result.papers:
        # 获取论文内容（需要PDF解析）
        paper_content = await fetch_paper_content(paper.pdf_url)
        
        # 抽取经验
        experiences = await extractor.extract_from_paper(paper_content)
        
        # 查看方法论
        if experiences.methodology:
            print(f"方法: {experiences.methodology.method_name}")
            print(f"适用: {experiences.methodology.applicable_domains}")

asyncio.run(research_workflow())
```

## 📈 性能指标

### 数据采集
- arXiv: ~100 papers/min (并发)
- Semantic Scholar: ~60 papers/min (受API限流)

### 经验抽取
- 单篇论文: ~30-60s (取决于LLM响应)
- 批处理: 支持并发控制

## 🤝 贡献指南

欢迎贡献！请遵循以下步骤：

1. Fork 项目
2. 创建特性分支 (`git checkout -b feature/AmazingFeature`)
3. 提交更改 (`git commit -m 'Add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 开启 Pull Request

## 📄 许可证

MIT License - 详见 LICENSE 文件

## 🙏 致谢

- arXiv API
- Semantic Scholar API
- OpenAI / Anthropic LLM APIs
