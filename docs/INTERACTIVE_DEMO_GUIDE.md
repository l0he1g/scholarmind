# ScholarMind Interactive Demo 使用指南

## 快速开始

### 1. 配置 API Key

在使用 ScholarMind 之前，需要配置 LLM API Key：

**选项 1: 使用环境变量**
```bash
export ANTHROPIC_API_KEY='your-api-key-here'
# 或
export OPENAI_API_KEY='your-api-key-here'
```

**选项 2: 使用 .env 文件**
```bash
# 在项目根目录创建 .env 文件
echo "ANTHROPIC_API_KEY=your-api-key-here" > .env
```

### 2. 运行交互式 Demo

```bash
# 激活虚拟环境
source .venv/bin/activate

# 运行主程序
python main.py
```

---

## 交互式流程

### Step 1/5: 研究主题选择

系统会提示您输入研究主题或问题：

```
========================================
Step 1/5: Research Topic Selection
========================================

Please enter your research topic or question.

Example topics:
1. "How to improve reasoning in large language models"
2. "Multi-step mathematical reasoning with transformers"
3. "Knowledge retrieval techniques for question answering"

Your research topic [or 'q' to quit]:
```

**操作**：
- 输入您的研究主题（至少 10 个字符）
- 输入 `q` 退出程序

**示例**：
```
How to improve reasoning in large language models
```

### Step 2/5: 论文采集配置

系统会自动从研究主题提取关键词，并显示配置选项：

```
========================================
Step 2/5: Paper Collection Setup
========================================

Research topic: How to improve reasoning in large language models

1. Keywords [auto-generated]: improve, reasoning, large, language, models
   - Accept (A) or Edit (E)?

2. Number of papers to collect [default: 20]:

3. Source domains [default: cs.AI, cs.CL, cs.LG]:
   - Available: cs.AI, cs.CL, cs.LG, cs.CV, cs.RO, cs.DB, cs.DC, stat.ML

4. Quality filters:
   - Minimum citation count [default: 0]:
   - Minimum publication year [default: 2020]:
```

**操作**：
- 按接受默认值或输入自定义值
- 输入 `A` 接受关键词，`E` 编辑关键词
- 直接按 Enter 使用默认值
- 输入 `q` 退出

**建议配置**：
- 初次使用：接受所有默认值
- 快速演示：将论文数设置为 5-10
- 深度研究：将论文数设置为 50-100

### Step 3/5: 经验抽取配置

```
========================================
Step 3/5: Experience Extraction Setup
========================================

Papers to be collected: 20

1. Extraction scope:
   (1) All papers (20 papers)
   (2) Top N papers by quality
   Enter choice [1-2, default: 1]:

2. Processing mode:
   (1) Sequential (slower, more stable)
   (2) Parallel (faster, may hit rate limits)
   Enter choice [1-2, default: 1]:

Note: Extraction requires LLM API calls (~1-2 minutes per paper)
```

**操作**：
- 选择抽取范围（所有论文或 Top N）
- 选择处理模式（顺序或并行）
- 输入 `q` 退出

**建议**：
- 首次使用：选择顺序模式（更稳定）
- 快速演示：选择 Top 5 论文
- API 有限流：选择顺序模式

### Step 4/5: 研究规划配置

```
========================================
Step 4/5: Research Planning Setup
========================================

Research topic: How to improve reasoning in large language models

1. Research problem statement:
   Current: How to conduct research on: How to improve reasoning in large language models
   (A) Accept  (E) Edit  (N) Enter new [default: A]:

2. Search configuration:
   Vector search weight [0.0-1.0, default: 0.7]:
   Keyword search weight: 0.30
```

**操作**：
- 接受、编辑或输入新的问题描述
- 调整搜索权重（向量搜索 vs 关键词搜索）
- 输入 `q` 退出

**建议**：
- 使用默认权重即可（0.7 向量 + 0.3 关键词）

### Step 5/5: 进化配置

```
========================================
Step 5/5: Self-Evolution Setup (Optional)
========================================

1. Enable feedback collection? (Y/n, default: Y):

2. Enable auto-evolution? (Y/n, default: Y):
   Learning rate [0.0-1.0, default: 0.1]:
   Decay factor [0.0-1.0, default: 0.95]:
```

**操作**：
- 选择是否启用反馈收集
- 选择是否启用自动进化
- 调整学习率和衰减因子
- 输入 `q` 退出

**建议**：
- 首次使用：全部启用（按 Enter 接受默认值）

### 执行确认

```
========================================
Pipeline Configuration Summary
========================================

Research Topic: How to improve reasoning in large language models
========================================

Step 1: Paper Collection
  Keywords: improve, reasoning, large, language, models
  Target papers: 20
  Domains: cs.AI, cs.CL, cs.LG

Step 2: Experience Extraction
  Scope: All papers
  Processing: sequential

Step 3: Search & Planning
  Problem: How to conduct research on: How to improve reasoning in large language models

Step 4: Self-Evolution
  Feedback collection: True
  Auto-evolution: True

Estimated execution time: 35.0 minutes

Ready to execute? (Y/n/q):
  Y - Start execution
  n - Review configuration
  q - Quit
```

**操作**：
- 输入 `Y` 开始执行
- 输入 `n` 重新配置
- 输入 `q` 退出

---

## 执行过程

执行过程中会显示实时进度：

```
======================================================================
[1/5] Starting: Paper Collection
======================================================================
  Query: improve, reasoning, large, language, models
  Domains: cs.AI, cs.CL, cs.LG
  🔍 Searching arXiv...
  Found 20 papers
  Filtering by quality...
  Saving to data/papers/metadata.json...

✅ Paper Collection completed!
   Items processed: 20
   Time taken: 15.3 seconds

======================================================================
[2/5] Starting: Experience Extraction
======================================================================
  Processing in sequential mode (more stable)
  Processing paper 1/20...
  Processing paper 2/20...
  ...

✅ Experience Extraction completed!
   Items processed: 18
   Time taken: 1254.7 seconds
```

---

## 执行报告

执行完成后会生成详细报告：

```
======================================================================
ScholarMind Pipeline Execution Report
======================================================================

📚 Paper Collection:
   Papers collected: 20
   Sources:
      - arxiv: 20

🔬 Experience Extraction:
   Papers processed: 20
   Experiences extracted: 180

🔍 Experience Indexing:
   Experiences indexed: 180

📋 Research Planning:
   Plan generated: Plan: How to conduct research on: How to improve...

🔄 Evolution Setup:
   Feedback collection: True
   Auto-evolution: True

💡 Next Steps:
   1. Review the generated research plan
   2. Execute the plan (manual or automated)
   3. Provide feedback for experience evolution

📂 Generated Data:
   Papers: data/papers/metadata.json
   Experiences: data/experiences/
   Search index: data/search/

⏱️  Total execution time: 1456.2 seconds (24.3 minutes)

======================================================================
✨ Pipeline completed successfully!
======================================================================
```

---

## 输出文件

执行完成后，以下文件会被生成：

### 1. 论文元数据
**路径**: `data/papers/metadata.json`
**内容**: 采集的论文元数据
```json
{
  "arxiv_1234.5678": {
    "paper_id": "arxiv_1234.5678",
    "title": "Paper Title",
    "authors": [...],
    "abstract": "...",
    ...
  }
}
```

### 2. 经验文件
**路径**: `data/experiences/*.json`
**内容**: 从每篇论文抽取的经验
```json
{
  "paper_id": "arxiv_1234.5678",
  "methodology": {...},
  "problem_decomposition": {...},
  "experiment_design": {...},
  "failures": [...],
  "domain_knowledge": {...},
  "reasoning_patterns": [...]
}
```

### 3. 搜索索引
**路径**: `data/search/experience_index.pkl`
**内容**: 用于语义搜索的索引文件

### 4. 研究计划
**路径**: `data/plans/plan_YYYYMMDD_HHMMSS.json`
**内容**: 生成的研究计划

### 5. 日志文件
**路径**: `logs/scholarmind.log`
**内容**: 详细的执行日志

---

## 常见问题

### Q: 如何中断执行？
A: 按 `Ctrl+C` 优雅中断

### Q: 执行时间太长怎么办？
A:
- 减少采集的论文数量
- 选择 Top N 而不是全部论文
- 只抽取部分类型的经验

### Q: 遇到 API 限流怎么办？
A:
- 使用顺序处理模式而非并行
- 稍后重试
- 减少并发数

### Q: 如何查看详细日志？
A: 查看 `logs/scholarmind.log` 文件

---

## 下一步

执行完成后，您可以：

1. **查看论文数据**
   ```bash
   cat data/papers/metadata.json | jq '. | length'
   ```

2. **查看经验数据**
   ```bash
   ls -la data/experiences/
   cat data/experiences/*.json | jq '.methodology'
   ```

3. **使用其他脚本**
   ```bash
   # 经验搜索
   python scripts/search.py

   # 研究规划
   python scripts/planner.py

   # 自学习进化
   python scripts/evolver.py
   ```

---

## 技术支持

如遇问题，请检查：
1. API Key 是否正确配置
2. 网络连接是否正常
3. 日志文件：`logs/scholarmind.log`
