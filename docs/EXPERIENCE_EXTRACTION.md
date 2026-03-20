# ScholarMind Experience Extraction Guide

## 1. 经验抽取过程概述

### 1.1 流程图

```
论文采集 → 内容解析 → 并行抽取 → 数据验证 → 结构化存储
    ↓          ↓          ↓          ↓          ↓
 arXiv等    title/     6类经验    Pydantic   JSON文件
           abstract    同时提取    验证       持久化
```

### 1.2 详细流程

**Phase 1: 论文采集** ([core/harvester/manager.py](../core/harvester/manager.py))
- 从 arXiv、Semantic Scholar 等源采集论文
- 提取元数据：标题、摘要、作者、发表时间等
- 存储到 `data/papers/metadata.json`

**Phase 2: 内容准备** ([main.py:217-241](../main.py#L217-L241))
```python
paper_dict = {
    'paper_id': 'arxiv_xxx',
    'title': 'NavTrust: Benchmarking...',
    'abstract': '本文提出...',
    'introduction': '...',  # 可选
    'methodology': '...',   # 可选
    'experiments': '...',   # 可选
    'limitations': '...',   # 可选
    'related_work': '...'   # 可选
}
```

**Phase 3: 并行抽取** ([core/extractor/llm_extractor.py:58-119](../core/extractor/llm_extractor.py#L58-L119))
```python
# 6个异步任务并发执行
results = await asyncio.gather(
    _extract_methodology(),           # 1. 研究方法论
    _extract_problem_decomposition(), # 2. 问题分解
    _extract_experiment_design(),     # 3. 实验设计
    _extract_failure_experiences(),   # 4. 失败经验
    _extract_domain_knowledge(),      # 5. 领域知识
    _extract_reasoning_patterns(),    # 6. 推理模式
)
```

**Phase 4: LLM 抽取** ([core/extractor/base.py:67-120](../core/extractor/base.py#L67-L120))
- 使用 Anthropic Claude / OpenAI GPT
- 带重试机制（最多3次，指数退避）
- JSON 格式输出
- 支持多种 JSON 解析模式

**Phase 5: 数据验证** ([core/extractor/llm_extractor.py:156-220](../core/extractor/llm_extractor.py#L156-L220))
- Pydantic 模型验证
- 类型检查（list、float、str）
- 范围验证（0-1 的评分）
- 必填字段检查

**Phase 6: 持久化存储**
- 保存为 `data/experiences/{paper_id}.json`
- 自动处理 datetime 序列化
- 支持增量更新

---

## 2. 输出 JSON 字段详解

### 2.1 顶层结构

```json
{
  "paper_id": "arxiv_2603.19229",          // 论文唯一ID
  "paper_title": "NavTrust: ...",          // 论文标题
  "extracted_at": "2026-03-20T21:10:04",  // 抽取时间
  "total_experiences": 9,                  // 经验总数
  "overall_confidence": 0.5                // 整体置信度
}
```

### 2.2 研究方法论 (methodology)

**用途**: 描述论文采用的核心研究方法和技术路线

**字段说明**:
```json
{
  "paradigm": "Empirical benchmarking",        // 研究范式（实证/理论/混合）
  "method_name": "NavTrust Benchmark",         // 方法名称
  "description": "系统化的鲁棒性评估框架...",    // 详细描述
  "innovation": "首个统一的多模态腐败框架...",   // 创新点
  "novelty_score": 0.8,                        // 创新性评分 [0.0-1.0]

  "components": [                              // 技术组件/工具
    "RGB Corruption Generator",
    "Depth Corruption Generator"
  ],

  "applicable_domains": [                      // 适用领域
    "Embodied AI",
    "Robotics"
  ],

  "applicable_problem_types": [                // 适用问题类型
    "Robustness Evaluation",
    "Vision-Language Navigation"
  ],

  "assumptions": [                             // 方法前提假设
    "真实世界导航不可避免有传感器噪声"
  ],

  "limitations": [                             // 方法局限性
    "依赖仿真环境对真实物理的模拟能力"
  ],

  "advantages": [                              // 优势
    "系统性识别SOTA模型的鲁棒性缺陷"
  ],

  "disadvantages": [                           // 劣势
    "需要大量计算资源"
  ],

  "reasoning": "作者选择此方法是因为..."       // 方法选择的理由
}
```

### 2.3 问题分解 (problem_decomposition)

**用途**: 描述复杂问题如何拆解为可管理的子问题

**字段说明**:
```json
{
  "original_problem": "现有具身导航代理在标称条件下...",    // 原始问题
  "problem_type": "evaluation_and_analysis",               // 问题类型
  "difficulty": 0.8,                                       // 整体难度 [0.0-1.0]

  "decomposition_strategy": "systematic_benchmarking",    // 分解策略名称
  "decomposition_logic": "作者将'可信导航'分解为两个阶段...", // 分解逻辑

  "sub_problems": [                                        // 子问题列表
    {
      "id": "sp1",                                         // 子问题ID
      "description": "构建统一基准框架...",                 // 描述
      "difficulty": 0.7,                                   // 难度评分
      "dependencies": []                                   // 依赖的子问题ID
    },
    {
      "id": "sp2",
      "description": "量化鲁棒性差距...",
      "difficulty": 0.5,
      "dependencies": ["sp1"]                              // sp2 依赖 sp1
    }
  ],

  "pattern": "sequential_pipeline",                       // 分解模式
  "solution_order": ["sp1", "sp2", "sp3", "sp4"]          // 建议解决顺序
}
```

**分解模式类型**:
- `sequential_pipeline`: 顺序流水线
- `parallel_independent`: 并行独立
- `hierarchical_decomposition`: 层次化分解
- `modular_design`: 模块化设计

### 2.4 实验设计 (experiment_design)

**用途**: 描述实验如何设置、评估如何进行

**字段说明**:
```json
{
  "objectives": [                                  // 实验目标
    "评估SOTA模型在真实腐败下的鲁棒性",
    "基准化性能退化情况"
  ],

  "datasets": [                                    // 使用的数据集
    "Habitat Matterport 3D (HM3D)",
    "REVERIE",
    "SOON"
  ],

  "dataset_selection_reason": "HM3D被选为主要仿真环境因为...", // 数据集选择理由

  "metrics": [                                     // 评估指标
    {
      "name": "Success Rate (SR)",                // 指标名称
      "description": "代理成功停止在目标指定距离内的百分比", // 说明
      "why_chosen": "这是导航任务的主要指标..."     // 选择理由
    }
  ],

  "baselines": [                                   // 基线方法
    {
      "name": "VLN models (EnvEdit, VLN-Transformer)", // 方法名
      "reason": "代表VLN领域的SOTA性能"            // 选择原因
    }
  ],

  "train_test_split": "使用HM3D的标准验证划分...",  // 训练测试划分
  "hyperparameter_settings": "学习率1e-4...",     // 超参数设置

  "statistical_tests": [                          // 统计检验方法
    "Relative Performance Drop (%)",
    "Mean Performance across severity levels"
  ],

  "ablation_design": "系统评估4种缓解策略..."      // 消融实验设计
}
```

### 2.5 失败经验 (failures)

**用途**: 记录论文中提到的尝试过但失败的方法及教训

**字段说明**:
```json
{
  "failures": [
    {
      "attempted_approach": "仅用标准监督学习训练可信度预测器",
      "why_failed": "这种方法无法泛化到未见过的环境（OOD问题）",
      "lessons_learned": "标准监督学习对于鲁棒性评估不足，模型会过拟合训练分布",
      "alternative_solution": "作者采用'从失败学习'框架，显式利用失败案例..."
    }
  ]
}
```

**关键价值**:
- 避免重复犯错
- 理解方法边界条件
- 学习替代解决方案

### 2.6 领域知识 (domain_knowledge)

**用途**: 提取论文涉及的关键概念、定理、工具

**字段说明**:
```json
{
  "domain": "Embodied AI / Robot Navigation",     // 所属领域

  "key_concepts": [                               // 关键概念
    {
      "concept": "Vision-Language Navigation (VLN)", // 概念名
      "definition": "具身代理必须遵循自然语言指令导航...", // 定义
      "importance": 0.95,                         // 重要性 [0.0-1.0]
      "related_concepts": [                       // 相关概念
        "Object-Goal Navigation",
        "Multimodal Learning"
      ]
    }
  ],

  "key_theorems": [                               // 关键定理/原理
    // 该论文主要是实证研究，无特定定理
  ],

  "common_tools": [                               // 常用工具/框架
    "Habitat",
    "AI2-THOR",
    "PyTorch",
    "ROS (Robot Operating System)"
  ],

  "best_practices": [                             // 最佳实践
    "仅标称条件评估不足；模型必须针对真实腐败进行压力测试",
    "统一基准框架应覆盖多种输入模态以识别特定失败点"
  ]
}
```

### 2.7 推理模式 (reasoning_patterns)

**用途**: 描述论文的思维过程和推理链条

**字段说明**:
```json
{
  "reasoning_patterns": [
    {
      "pattern_name": "Trustworthiness via Systematic Corruption Benchmarking",
      "context": "适用于评估开放世界环境中的AI系统...",  // 适用场景

      "steps": [                                   // 推理步骤
        {
          "step_number": 1,
          "description": "识别评估环境与部署现实之间的差距",
          "rationale": "现有基准创建虚假的安全感..." // 该步骤的理由
        },
        {
          "step_number": 2,
          "description": "构建多模态腐败的统一框架",
          "rationale": "具身系统依赖多种输入..."
        }
      ],

      "key_insights": [                            // 关键洞察
        "干净数据集上的性能不能代表真实世界可靠性",
        "可信度需要测试数据分布的尾部（腐败、噪声）"
      ]
    }
  ]
}
```

---

## 3. 实际应用场景

### 3.1 研究规划器 (Planner)
- 使用 `methodology` 选择合适的研究方法
- 参考 `problem_decomposition` 分解新问题
- 应用 `reasoning_patterns` 进行思维推理

### 3.2 知识图谱 (Knowledge Graph)
- 从 `domain_knowledge` 提取概念节点
- 建立 `related_concepts` 之间的关系
- 使用 `importance` 权重构建语义网络

### 3.3 经验进化 (Evolver)
- 统计 `usage_count` 和 `success_count`
- 基于 `confidence_score` 优化经验质量
- 从 `failures` 中学习避免重复错误

### 3.4 相似度检索
- 使用 `embedding` 向量进行语义检索
- 基于 `applicable_domains` 过滤相关经验
- 根据 `novelty_score` 排序推荐

---

## 4. 配置参数

### 4.1 LLM 配置 ([config/settings.yaml](../config/settings.yaml))
```yaml
extractor:
  llm:
    provider: anthropic           # 或 'openai'
    model: claude-3-5-sonnet-20241022
    temperature: 0.2              # 低温度保证输出稳定
    max_tokens: 4096
    max_retries: 3               # 失败重试次数
    retry_delay: 1.0             # 重试延迟（秒）
```

### 4.2 批处理配置
```yaml
extractor:
  batch:
    batch_size: 5                # 每批处理论文数
    max_concurrent: 3            # 最大并发数
```

### 4.3 抽取维度
```yaml
extractor:
  dimensions:
    - methodology                # 研究方法论
    - problem_decomposition      # 问题分解
    - experiment_design          # 实验设计
    - limitations                # 局限性
    - related_work               # 相关工作
```

---

## 5. 示例输出

完整示例见: [data/experiences/arxiv_2603.19229.json](../data/experiences/arxiv_2603.19229.json)

**统计信息**:
- 总经验数: 9 条
- 研究方法论: 1 条
- 问题分解: 1 条 (含 4 个子问题)
- 实验设计: 1 条 (含 3 个指标、3 个基线)
- 失败经验: 3 条
- 领域知识: 1 条 (含 6 个核心概念)
- 推理模式: 2 条

---

## 6. 错误处理与重试

### 6.1 网络错误
- 自动重试 3 次（可配置）
- 指数退避策略：1s → 2s → 4s
- 记录详细错误日志

### 6.2 JSON 解析错误
- 支持多种 JSON 格式：
  - Markdown 代码块: ````json {...} ````
  - 纯 JSON: `{...}`
  - 带前缀: `JSON: {...}`
- 自动提取最内层的 JSON 对象
- 失败时返回空对象（不中断流程）

### 6.3 数据验证错误
- Pydantic 自动类型检查
- 自动修复常见错误：
  - 数组字段不是 list → 转为空数组
  - 评分超出范围 → 裁剪到 [0.0, 1.0]
- 验证失败返回 `None`（不影响其他经验抽取）

---

## 7. 最佳实践

1. **提供完整的论文内容**
   - 至少需要 `title` 和 `abstract`
   - 提供各章节内容可提高抽取质量

2. **选择合适的 LLM 模型**
   - Claude 3.5 Sonnet: 适合结构化抽取
   - GPT-4: 备选方案

3. **调整 temperature**
   - 0.0-0.3: 输出稳定，适合生产环境
   - 0.4-0.7: 更有创造性，适合探索

4. **监控 API 成本**
   - 每篇论文约需 6 次 LLM 调用
   - 建议设置 `max_tokens` 限制

5. **增量更新**
   - 已抽取的论文会自动跳过
   - 删除对应 JSON 文件可重新抽取

---

## 8. 相关文件

- [core/extractor/llm_extractor.py](../core/extractor/llm_extractor.py) - LLM 抽取器实现
- [core/extractor/models.py](../core/extractor/models.py) - 数据模型定义
- [core/extractor/prompts.py](../core/extractor/prompts.py) - 提示词模板
- [core/extractor/base.py](../core/extractor/base.py) - 基类和重试逻辑
- [main.py](../main.py) - 演示入口
