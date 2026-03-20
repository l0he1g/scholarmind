# 配置项清理说明

## 已删除的无用配置项

### 1. 应用配置 (app)
- ❌ `app.name` - 未使用
- ❌ `app.version` - 未使用
- ❌ `app.debug` - 未使用

### 2. 采集器配置 (harvester)

#### PubMed (完全未实现)
- ❌ `harvester.pubmed.*` - PubMedHarvester 类未实现，配置完全无用

#### Semantic Scholar
- ❌ `harvester.semantic_scholar.fields_of_study` - 虽然在模型中定义，但实际搜索时未使用

#### 质量过滤
- ❌ `harvester.quality_filter.max_papers_per_batch` - 未使用

### 3. 抽取器配置 (extractor)

#### 抽取维度
- ❌ `extractor.dimensions` - 读取后未使用，代码固定抽取6类经验

#### 批处理配置
- ❌ `extractor.batch.batch_size` - 未使用
- ❌ `extractor.batch.max_concurrent` - 未使用（代码直接用 asyncio.gather 并发所有任务）

### 4. 搜索引擎配置 (search)
- ❌ 整个 `search` 配置块 - 代码未从配置文件读取，而是直接硬编码在 scripts/search.py 中

### 5. 规划器配置 (planner)
- ❌ 整个 `planner` 配置块 - 未实现
- ❌ 对应的 `get_planner_config()` 方法已删除

### 6. 进化器配置 (evolver)
- ❌ 整个 `evolver` 配置块 - 未实现
- ❌ 对应的 `get_evolver_config()` 方法已删除

### 7. 知识图谱配置 (kgraph)
- ❌ 对应的 `get_kgraph_config()` 方法已删除（配置文件中已无此块）

---

## 保留的有效配置项

### harvester.arxiv
- ✅ `enabled` - 启用/禁用 arXiv 采集
- ✅ `base_url` - API 地址
- ✅ `max_results_per_query` - 每次查询最大结果数
- ✅ `delay_between_requests` - 请求延迟（防止限流）
- ✅ `categories` - 默认分类列表

### harvester.semantic_scholar
- ✅ `enabled` - 启用/禁用 S2 采集
- ✅ `base_url` - API 地址
- ✅ `api_key` - API密钥（从环境变量覆盖）
- ✅ `max_results_per_query` - 每次查询最大结果数
- ✅ `delay_between_requests` - 请求延迟

### harvester.quality_filter
- ✅ `min_citation_count` - 最少引用数阈值
- ✅ `min_year` - 最早年份筛选

### harvester.storage
- ✅ `papers_dir` - 论文存储目录
- ✅ `metadata_db` - 元数据数据库路径

### extractor.llm
- ✅ `provider` - LLM 提供商 (anthropic/openai)
- ✅ `model` - 模型名称
- ✅ `temperature` - 生成温度
- ✅ `max_tokens` - 最大token数
- ✅ `max_retries` - 失败重试次数
- ✅ `retry_delay` - 重试延迟

### logging
- ✅ `level` - 日志级别
- ✅ `format` - 日志格式
- ✅ `file` - 日志文件路径
- ✅ `rotation` - 日志轮转设置

---

## 修改的文件

1. **config/settings.yaml** - 删除所有无用配置项
2. **config/__init__.py** - 删除无用的 getter 方法:
   - `get_kgraph_config()`
   - `get_planner_config()`
   - `get_evolver_config()`
3. **core/extractor/llm_extractor.py** - 删除未使用的配置读取:
   - `self.batch_size`
   - `self.max_concurrent`
   - `self.dimensions`

---

## 清理前后对比

**清理前**: 138 行
**清理后**: 48 行
**减少**: 90 行 (65%)

---

## 验证

运行以下命令验证配置正常加载：

```bash
python -c "from config import config; print('Config OK')"
```

预期输出：`Config OK`
