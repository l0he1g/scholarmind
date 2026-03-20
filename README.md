# ScholarMind - 经验自进化 Deep Research Agent

一个能够从海量学术论文中自主学习研究经验，并基于此进行智能化研究规划的 AI Agent。

## 📊 快速参考

| Phase | 功能 | 脚本 | 输入 | 输出 |
|-------|------|------|------|------|
| Phase 1 | 论文采集 | `scripts/harvest.py` | 关键词配置 | `data/papers/metadata.json` |
| Phase 2 | 经验抽取 | `scripts/extraction.py` | `data/papers/metadata.json` | `data/experiences/*.json` |
| Phase 3 | 经验搜索 | `scripts/search.py` | `data/experiences/*.json` | 搜索结果 |
| Phase 4 | 研究规划 | `scripts/planner.py` | `data/experiences/*.json` | 研究计划 |
| Phase 5 | 自学习 | `scripts/evolver.py` | `data/experiences/*.json` | 学习报告 |

## 🎯 项目愿景

让 AI 具备"站在巨人肩膀上"的能力：
- 📚 从论文中抽取人类专家的研究方法论
- 🔍 构建可检索的研究经验搜索引擎
- 🔬 基于经验智能规划研究路径
- 🔄 通过实践反馈持续自我进化

## ✨ 主要特性

- **真实数据驱动** - 所有演示脚本使用真实论文数据，无 mock 数据
- **多阶段流程** - 论文采集 → 经验抽取 → 智能搜索 → 研究规划 → 自我进化
- **LLM 原生** - 深度集成 Claude/GPT 等大语言模型
- **可扩展架构** - 模块化设计，易于添加新的数据源和功能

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
│   ├── harvester/             # 论文采集
│   │   ├── __init__.py
│   │   ├── models.py          # 数据模型
│   │   ├── base.py            # 采集器基类
│   │   ├── arxiv_source.py    # arXiv 采集器
│   │   └── manager.py         # 采集管理器
│   │
│   ├── extractor/             # 经验抽取
│   │   ├── __init__.py
│   │   ├── models.py          # 经验数据模型
│   │   ├── base.py            # 抽取器基类
│   │   ├── prompts.py         # LLM Prompts
│   │   ├── llm_extractor.py   # LLM 经验抽取器
│   │   └── manager.py         # 抽取管理器
│   │
│   ├── search/                # 经验搜索引擎
│   │   ├── __init__.py
│   │   └── engine.py          # 向量+关键词混合搜索引擎
│   │
│   ├── planner/               # 研究规划引擎
│   │   ├── __init__.py
│   │   ├── models.py          # 规划数据模型
│   │   ├── llm_client.py      # LLM 客户端
│   │   ├── problem_analyzer.py # 问题分析
│   │   ├── strategy_generator.py # 策略生成
│   │   ├── path_planner.py    # 路径规划
│   │   └── engine.py          # 规划引擎主入口
│   │
│   └── evolver/               # 自学习进化系统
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
├── scripts/                  # 演示脚本
│   ├── harvest.py           # 论文采集演示
│   ├── extraction.py        # 经验抽取演示
│   ├── search.py            # 经验搜索演示
│   ├── planner.py           # 研究规划演示
│   └── evolver.py           # 自学习演示
├── main.py                   # 主入口（交互式向导）
├── requirements.txt          # 依赖
└── README.md                # 说明文档
```

## 🚀 快速开始

> **注意**：所有演示脚本现在使用真实数据（来自 `data/` 目录），不再使用 mock 数据。

### 1. 安装依赖

```bash
# 克隆项目
git clone <repository-url>
cd scholarmind

# 创建虚拟环境
python -m venv venv
source venv/bin/activate  # Linux/Mac
# 或 venv\Scripts\activate  # Windows

# 安装基础依赖
pip install -r requirements.txt

# 可选：安装增强功能依赖
pip install faiss-cpu  # CPU 加速向量搜索
# 或
pip install faiss-gpu   # GPU 加速（需要 CUDA）
```

### 依赖说明

**必需依赖**:
- `anthropic` - Claude API 调用
- `openai` - OpenAI API（可选替代）
- `pydantic` - 数据验证
- `loguru` - 日志记录
- `aiohttp` - 异步 HTTP 请求
- `pyyaml` - 配置文件解析

**可选依赖**:
- `faiss-cpu` / `faiss-gpu` - 加速向量搜索（推荐大数据量时使用）
- `sentence-transformers` - 本地向量嵌入模型
- `torch` - 本地嵌入模型支持

### 2. 配置环境变量

```bash
# 创建 .env 文件
cp .env.example .env

# 编辑 .env 文件，填入 API Keys
ANTHROPIC_API_KEY=your_anthropic_api_key          # 推荐
OPENAI_API_KEY=your_openai_api_key                # 可选
```

### 3. 运行演示

**交互式完整流程（推荐新用户）：**
```bash
python main.py
```
启动交互式向导，逐步引导您完成完整工作流程：
1. 📥 论文采集
2. 🧠 经验抽取
3. 🔍 搜索索引
4. 📋 研究规划
5. 🔄 自我进化

**Phase 1 - 论文采集（自然语言交互）：**
```bash
# 使用自然语言查询
python scripts/harvest.py "如何提高大模型的推理能力？"

# 指定结果数量
python scripts/harvest.py "transformer 架构改进" --max-results 20

# 仅生成搜索策略（不执行采集）
python scripts/harvest.py "mixture of experts" --plan-only
```
结果保存到 `data/papers/metadata.json`

**注意**: 采集脚本使用 LLM 进行智能规划和筛选，需要配置 `ANTHROPIC_API_KEY` 或 `OPENAI_API_KEY`

**Phase 2 - 经验抽取演示：**
```bash
python scripts/extraction.py
```
从真实论文元数据中抽取研究经验，结果保存到 `data/experiences/`

**Phase 3 - 经验搜索演示：**
```bash
python scripts/search.py
```
从已抽取的经验中搜索相关内容（需要先运行 extraction.py）

**Phase 4 - 研究规划演示：**
```bash
python scripts/planner.py
```
基于真实经验生成研究规划（需要先运行 extraction.py）

**Phase 5 - 自学习演示：**
```bash
python scripts/evolver.py
```
演示反馈记录、经验更新、遗忘机制等自学习功能

## 📊 Phase 1: 论文采集

### 支持的数据源

| 数据源 | 状态 | 说明 |
|--------|------|------|
| arXiv | ✅ | CS/AI/Math 领域论文 |
| PubMed | 🚧 | 生物医学领域（待扩展）|
| PDF 上传 | 🚧 | 本地论文解析（待扩展）|

### 采集特性

- ✅ **自然语言交互**：用自然语言描述研究需求即可
- 🤖 **LLM 智能规划**：自动生成多轮搜索策略
- 🔄 **多轮搜索**：自动调整关键词提高召回率
- 📊 **相关性评估**：LLM 评估每篇论文的相关性并给出理由
- ✅ 智能去重（ID+标题相似度）
- ✅ 质量过滤（引用数、年份、评分）
- ✅ 增量更新
- ✅ 持久化存储（JSON）

### 使用示例

```bash
# 示例 1: 自然语言查询
python scripts/harvest.py "类似于 Attention is All You Need 的最新架构"

# 示例 2: 中文查询
python scripts/harvest.py "大模型推理加速方法"

# 示例 3: 指定结果数量
python scripts/harvest.py "Mixture of Experts 最新进展" --max-results 20

# 示例 4: 仅查看搜索策略（不执行采集）
python scripts/harvest.py "transformer 架构改进" --plan-only
```

### 智能采集流程

```
用户自然语言需求
        ↓
LLM 分析需求 → 生成搜索策略（多轮）
        ↓
执行多轮 arXiv 搜索
        ↓
LLM 评估每篇论文相关性（给出理由）
        ↓
按相关性排序并返回 Top 结果
```

### 代码示例

```python
import asyncio
from core.intelligent_harvester import IntelligentHarvestManager

async def main():
    # 初始化智能采集器
    manager = IntelligentHarvestManager(config)

    # 自然语言查询
    result = await manager.intelligent_harvest(
        user_query="如何提高大模型的推理能力？",
        max_results=20
    )

    print(f"发现 {result.total_papers} 篇论文")
    print(f"返回 {len(result.ranked_papers)} 篇高相关论文")

    # 查看Top论文
    for paper in result.ranked_papers[:5]:
        print(f"- {paper.title}")
        print(f"  相关性: {paper.relevance_score:.2f}")
        print(f"  理由: {paper.reasoning}")

asyncio.run(main())
```

## 🧠 Phase 2: 经验抽取

> **真实数据**：extraction.py 从 `data/papers/metadata.json` 加载真实论文元数据进行抽取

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
from core.extractor import ExtractionManager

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

## 🔍 Phase 3: 经验搜索引擎

> **真实数据**：search.py 从 `data/experiences/` 加载已抽取的经验数据进行搜索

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
from core.search import ExperienceSearchEngine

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

## 🎯 Phase 4: 研究规划引擎

> **真实数据**：planner.py 基于真实经验数据生成研究问题并制定规划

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
from core.planner import ResearchPlanner, LLMClient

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

## 🔄 Phase 5: 自学习进化系统

> **真实数据**：evolver.py 使用真实经验 ID 演示反馈记录和有效性追踪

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
from core.evolver import AutoEvolver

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

### Phase 1: 基础采集
- [x] 项目脚手架搭建
- [x] arXiv 采集器（支持关键词、分类、时间范围）
- [x] 采集管理器（多源并发、去重、过滤）
- [ ] PubMed 采集器（扩展）
- [ ] PDF 解析器（扩展）

### Phase 2: 经验抽取
- [x] LLM 经验抽取模块（支持 Anthropic/OpenAI）
- [x] 研究方法论抽取（Prompt 设计）
- [x] 问题分解模式抽取
- [x] 实验设计模式抽取
- [x] 失败经验抽取
- [x] 领域知识抽取
- [x] 推理模式抽取
- [x] 批量抽取管理器
- [ ] 向量嵌入生成（扩展到 Phase 3）

### Phase 3: 经验搜索引擎
- [x] 向量嵌入生成器（支持 OpenAI / 本地模型 / TF-IDF）
- [x] 向量检索（FAISS / numpy）
- [x] 关键词检索（倒排索引）
- [x] 混合搜索（加权组合）
- [x] 经验索引管理
- [ ] 与抽取模块集成（Pipeline）

### Phase 4: 研究规划引擎
- [x] 问题分析模块（问题类型、领域、难度评估）
- [x] 策略生成模块（基于经验生成策略建议）
- [x] 路径规划模块（阶段划分、任务分解、里程碑）
- [x] 资源需求估算（GPU/CPU、存储、技能）
- [x] 风险评估与缓解策略
- [ ] 可视化界面（可选扩展）

### Phase 5: 自学习进化系统
- [x] 效果评估系统（移动平均、成功率统计）
- [x] 经验更新机制（权重调整、置信度计算）
- [x] 知识合并算法（相似度检测、冲突处理）
- [x] 遗忘机制（时间衰减、低有效性清理）
- [x] 学习周期编排
- [x] 统计报告生成

## 🔧 配置说明

### 数据源配置

当前支持的数据源：
- **arXiv** ✅ - CS/AI/Math 领域论文，无需 API Key
- **PubMed** 🚧 - 生物医学领域（待扩展）
- **PDF 上传** 🚧 - 本地论文解析（待扩展）

> 注意：Semantic Scholar 支持已移除，项目现在专注于 arXiv 数据源。

### 完整配置示例

编辑 `config/settings.yaml` 自定义配置：

```yaml
# 论文采集配置
harvester:
  arxiv:
    max_results_per_query: 100
    delay_between_requests: 3  # 避免被限流
    categories:
      - "cs.AI"      # 人工智能
      - "cs.CL"      # 计算语言学/NLP
      - "cs.LG"      # 机器学习
      - "cs.CV"      # 计算机视觉
      - "cs.RO"      # 机器人
      - "stat.ML"    # 统计学习

  # 质量过滤
  quality_filter:
    min_citation_count: 0  # 最少引用数（0=不限制）
    min_year: 2020         # 最早年份

  # 存储配置
  storage:
    papers_dir: "data/papers"
    metadata_db: "data/papers/metadata.json"

# 经验抽取配置
extractor:
  llm:
    provider: "anthropic"  # 或 "openai"
    model: "claude-3-5-sonnet-20241022"
    temperature: 0.2
    max_tokens: 4096
    max_retries: 3        # API 调用失败重试次数
    retry_delay: 1.0      # 重试延迟（秒）

  # 抽取维度
  dimensions:
    - "methodology"           # 研究方法论
    - "problem_decomposition" # 问题分解
    - "experiment_design"     # 实验设计
    - "limitations"           # 局限性

# 日志配置
logging:
  level: "INFO"  # 生产环境推荐 INFO，调试用 DEBUG
  format: "{time:YYYY-MM-DD HH:mm:ss} | {level} | {name}:{function}:{line} - {message}"
  file: "logs/scholarmind.log"
  rotation: "10 MB"
```

## 📝 完整使用流程

> **数据流向**：论文采集 → 经验抽取 → 经验索引 → 智能搜索 → 研究规划 → 反馈进化

### 数据文件位置

- **论文元数据**：`data/papers/metadata.json` - 由采集器生成
- **抽取的经验**：`data/experiences/*.json` - 由抽取器生成
- **搜索索引**：内存中（运行时构建）

### 工作流程示例

```bash
# 步骤 1: 论文采集（Phase 1）
python scripts/harvest.py "你的研究问题"
# 输出: data/papers/metadata.json

# 步骤 2: 经验抽取（Phase 2）
python scripts/extraction.py
# 输入: data/papers/metadata.json
# 输出: data/experiences/*.json

# 步骤 3: 经验搜索（Phase 3）
python scripts/search.py
# 输入: data/experiences/*.json
# 创建: data/search/experience_index.pkl

# 步骤 4: 研究规划（Phase 4）
python scripts/planner.py
# 输入: data/experiences/*.json
# 输出: data/plans/*.json

# 步骤 5: 自学习进化（Phase 5）
python scripts/evolver.py
# 输入: data/experiences/*.json
```

**快捷方式**：运行 `python main.py` 启动交互式向导，逐步完成全部流程

```python
import asyncio
import json
from pathlib import Path
from core.harvester import HarvestManager, ResearchQuery
from core.extractor import ExtractionManager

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
        # 从已下载的论文元数据构造输入
        paper_content = {
            'paper_id': paper.paper_id,
            'title': paper.title,
            'abstract': paper.abstract,
            # ... 其他字段
        }

        # 抽取经验
        experiences = await extractor.extract_from_paper(paper_content)

        # 保存到 data/experiences/
        output_file = Path(f"data/experiences/{paper.paper_id}.json")
        output_file.write_text(experiences.model_dump_json(indent=2))

        # 查看方法论
        if experiences.methodology:
            print(f"方法: {experiences.methodology.method_name}")
            print(f"适用: {experiences.methodology.applicable_domains}")

asyncio.run(research_workflow())
```

## 📈 性能指标

### 数据采集
- arXiv: ~100 papers/min (并发)

### 经验抽取
- 单篇论文: ~30-60s (取决于LLM响应)
- 批处理: 支持并发控制

### 搜索响应
- 内存索引: < 100ms
- 向量检索: ~50-200ms (取决于数据量)

### 资源需求
| 场景 | 内存 | 存储 | API 调用 |
|------|------|------|---------|
| 基础运行 | ~512MB | ~100MB | 无 |
| 批量抽取 | ~2GB | ~500MB | 需 LLM API |
| 大规模搜索 | ~1GB | ~1GB | 无（本地） |

### 数据规模参考
- 单篇论文经验: ~50-100KB
- 100 篇论文: ~5-10MB
- 1000 篇论文: ~50-100MB

## 🔧 故障排除

### 常见问题

#### 1. API Key 未设置
**错误信息**: `⚠️ 未检测到 LLM API Key`

**解决方案**:
```bash
# 确保 .env 文件存在并包含 API Key
echo "ANTHROPIC_API_KEY=your_key_here" >> .env
```

#### 2. 未找到经验数据
**错误信息**: `⚠️ 未找到经验数据，请先运行 extraction.py`

**解决方案**:
```bash
# 按正确顺序运行脚本
python scripts/extraction.py  # 先抽取经验
python scripts/search.py       # 再搜索
```

#### 3. 采集超时
**错误信息**: `Request timeout` 或连接错误

**解决方案**:
在 `config/settings.yaml` 中调整：
```yaml
harvester:
  arxiv:
    delay_between_requests: 5  # 增加延迟
    max_results_per_query: 50  # 减少单次请求数量
```

#### 4. 内存不足
**错误信息**: `MemoryError` 或系统卡顿

**解决方案**:
- 处理更少的论文：减少 `max_results`
- 关闭其他应用释放内存
- 分批处理数据

### 调试模式

启用详细日志进行调试：
```bash
# 修改配置文件
# 编辑 config/settings.yaml
logging:
  level: "DEBUG"

# 然后运行脚本
python scripts/extraction.py
```

### 获取帮助

如遇到其他问题：
1. 检查日志文件：`logs/scholarmind.log`
2. 确保依赖版本正确：`pip list | grep -E "(anthropic|openai|pydantic)"`
3. 查看项目 Issues 页面

## 🔄 更新日志

### v1.0.0 (2026-03-20)
- ✅ 移除所有 Semantic Scholar 相关代码和配置
- ✅ 所有脚本改为使用真实数据（从 `data/` 目录加载）
- ✅ 重命名演示脚本（移除 `demo_` 前缀）
- ✅ 简化数据源配置，专注于 arXiv
- 📝 更新文档以反映真实数据使用方式

### 之前版本
- 完成全部 5 个 Phase 的核心功能
- 支持多源论文采集、经验抽取、智能搜索、研究规划和自学习进化

## 🤝 贡献指南

欢迎贡献！请遵循以下步骤：

### 开发环境设置

```bash
# 1. Fork 并克隆项目
git clone https://github.com/your-username/scholarmind.git
cd scholarmind

# 2. 创建虚拟环境
python -m venv venv
source venv/bin/activate

# 3. 安装依赖
pip install -r requirements.txt

# 4. 安装开发工具（可选）
pip install black isort pytest
```

### 提交规范

使用语义化提交信息：
- `feat:` - 新功能
- `fix:` - Bug 修复
- `docs:` - 文档更新
- `refactor:` - 代码重构
- `test:` - 测试相关
- `chore:` - 构建/工具链相关

示例：
```bash
git commit -m "feat: add support for PubMed harvester"
git commit -m "fix: correct import paths in README examples"
```

### Pull Request 流程

1. 创建特性分支: `git checkout -b feature/AmazingFeature`
2. 提交更改: `git commit -m 'Add some AmazingFeature'`
3. 推送分支: `git push origin feature/AmazingFeature`
4. 开启 Pull Request

### 代码规范

- 遵循 PEP 8 风格指南
- 使用 Black 进行代码格式化: `black .`
- 使用 isort 排序导入: `isort .`
- 添加适当的文档字符串和注释

## 📄 许可证

本项目采用 **MIT License** - 详见 [LICENSE](LICENSE) 文件

### 关键条款

✅ **允许**:
- 商业使用
- 修改和分发
- 私人使用
- 再许可（需包含原始许可证）

⚠️ **要求**:
- 必须在所有副本或实质性部分中包含版权声明和许可声明
- 软件按"原样"提供，不提供任何形式的担保

### 版权声明

Copyright (c) 2026 ScholarMind Contributors

## 🙏 致谢

- arXiv API
- OpenAI / Anthropic LLM APIs
