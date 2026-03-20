# 向量嵌入模型配置指南

## 默认配置：硅基流动 BAAI/bge-m3

本项目默认使用硅基流动的 BAAI/bge-m3 模型进行向量嵌入。

### 模型信息
- **模型名称**: BAAI/bge-m3
- **向量维度**: 1024
- **特点**:
  - 支持多语言（中英文）
  - 支持最长 8192 token 输入
  - 优秀的语义理解能力
  - 性价比高

### 配置步骤

#### 1. 获取 API Key
访问 [硅基流动官网](https://cloud.siliconflow.cn/account/ak) 注册并获取 API Key

#### 2. 配置环境变量
在项目根目录创建 `.env` 文件：
```bash
cp .env.example .env
```

编辑 `.env` 文件，添加 API Key：
```bash
SILICONFLOW_API_KEY=your_siliconflow_api_key_here
```

#### 3. 验证配置
配置文件 `config/settings.yaml` 中的默认配置：
```yaml
search:
  embedding:
    provider: "openai"
    base_url: "https://api.siliconflow.cn/v1"
    model: "BAAI/bge-m3"
    dimension: 1024
```

#### 4. 测试运行
```bash
.venv/bin/python scripts/search.py
```

## 其他可选配置

### OpenAI 官方 API
如果需要使用 OpenAI 官方的嵌入模型：

```yaml
search:
  embedding:
    provider: "openai"
    base_url: null  # 不设置，使用官方 endpoint
    model: "text-embedding-3-small"  # 1536维
    dimension: 1536
```

环境变量：
```bash
OPENAI_API_KEY=your_openai_api_key
```

### 本地模型（免费）
使用 sentence-transformers 本地模型：

```bash
# 安装依赖
pip install sentence-transformers
```

配置：
```yaml
search:
  embedding:
    provider: "local"
    model: "all-MiniLM-L6-v2"
    dimension: 384
```

### TF-IDF（无外部依赖）
最简单的回退方案，无需 API Key：

```yaml
search:
  embedding:
    provider: "tfidf"
    dimension: 512
```

## 模型对比

| Provider | 模型 | 维度 | 质量 | 成本 | 延迟 |
|----------|------|------|------|------|------|
| **硅基流动** | BAAI/bge-m3 | 1024 | ⭐⭐⭐⭐⭐ | 💰 低 | ~200ms |
| OpenAI | text-embedding-3-small | 1536 | ⭐⭐⭐⭐⭐ | 💰💰 中 | ~300ms |
| OpenAI | text-embedding-3-large | 3072 | ⭐⭐⭐⭐⭐ | 💰💰💰 高 | ~500ms |
| 本地 | all-MiniLM-L6-v2 | 384 | ⭐⭐⭐⭐ | 免费 | ~50ms |
| TF-IDF | 简单哈希 | 自定义 | ⭐⭐ | 免费 | ~10ms |

## 常见问题

### Q: 为什么选择 BAAI/bge-m3？
A:
- 性能接近 OpenAI 模型
- 支持中英文混合文本
- 成本远低于 OpenAI
- 在学术文本上表现优秀

### Q: 如何切换模型？
A: 修改 `config/settings.yaml` 中的 `search.embedding` 配置即可

### Q: API Key 未设置会怎样？
A: 系统会自动回退到 TF-IDF 方案，无需额外配置

### Q: 如何查看当前使用的配置？
A: 运行 `scripts/search.py` 时会显示当前配置信息
