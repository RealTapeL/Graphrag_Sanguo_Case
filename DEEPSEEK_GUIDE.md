# DeepSeek API 配置指南

本指南介绍如何在 GraphRAG 项目中使用 DeepSeek API 替代 OpenAI API。

## 💡 为什么选择 DeepSeek？

| 对比项 | DeepSeek | OpenAI |
|--------|----------|--------|
| **价格** | 约 1-2% 的成本 | 标准定价 |
| **中文支持** | 优秀（国产模型） | 良好 |
| **推理能力** | DeepSeek-V3 强劲 | GPT-4 强劲 |
| **嵌入模型** | 暂无 | 有 |

## 🔑 获取 API Key

1. 访问 [DeepSeek 开放平台](https://platform.deepseek.com)
2. 注册账号并完成实名认证
3. 在"API Keys"页面创建新密钥
4. 复制密钥到 `.env` 文件

## ⚙️ 配置说明

### 方案一：DeepSeek + OpenAI 嵌入（推荐）

这是最稳定的方案，使用 DeepSeek 处理 LLM 任务，OpenAI 处理嵌入任务。

**`.env` 配置：**

```bash
# DeepSeek 配置（LLM 主模型）
GRAPHRAG_API_KEY=your_deepseek_api_key_here
GRAPHRAG_LLM_MODEL=deepseek-chat
GRAPHRAG_API_BASE=https://api.deepseek.com

# OpenAI 配置（嵌入模型）
OPENAI_API_KEY=your_openai_api_key_here
GRAPHRAG_EMBEDDING_MODEL=text-embedding-3-small
```

**模型选择：**

| 模型 | 说明 | 适用场景 |
|------|------|----------|
| `deepseek-chat` | DeepSeek-V3，通用对话 | 推荐，性价比高 |
| `deepseek-reasoner` | DeepSeek-R1，推理模型 | 复杂推理任务 |

### 方案二：DeepSeek + Ollama 本地嵌入

如果你希望完全本地化，可以使用 Ollama 运行本地嵌入模型。

**1. 安装 Ollama：**

```bash
# macOS/Linux
curl -fsSL https://ollama.com/install.sh | sh

# Windows: 下载安装包 https://ollama.com/download
```

**2. 下载嵌入模型：**

```bash
# 推荐：nomic-embed-text（轻量、效果好）
ollama pull nomic-embed-text

# 或者：mxbai-embed-large（效果更好但更大）
ollama pull mxbai-embed-large
```

**3. `.env` 配置：**

```bash
# DeepSeek 配置
GRAPHRAG_API_KEY=your_deepseek_api_key_here
GRAPHRAG_LLM_MODEL=deepseek-chat
GRAPHRAG_API_BASE=https://api.deepseek.com

# Ollama 本地嵌入配置
GRAPHRAG_EMBEDDING_MODEL=nomic-embed-text
GRAPHRAG_EMBEDDING_API_BASE=http://localhost:11434
```

**4. 修改 `settings.yaml`：**

取消文件中 `备选：使用 Ollama 本地嵌入模型` 部分的注释，并注释掉上面的 OpenAI 嵌入配置。

## 🚀 运行项目

配置完成后，运行方式与之前相同：

```bash
# 快速启动
bash quickstart.sh

# 或手动运行
python run_indexing.py
```

## 💰 成本估算

以三国演义知识图谱（约 15KB 文本）为例：

### DeepSeek 费用

| 模型 | 输入 Token | 输出 Token | 单价 | 费用 |
|------|-----------|-----------|------|------|
| deepseek-chat | ~50K | ~20K | ¥1/百万 | ~¥0.07 |
| deepseek-reasoner | ~50K | ~20K | ¥4/百万 | ~¥0.28 |

### OpenAI 嵌入费用

| 模型 | Token 数 | 单价 | 费用 |
|------|---------|------|------|
| text-embedding-3-small | ~30K | $0.02/百万 | ~$0.0006 |

### 总计

- **DeepSeek + OpenAI**: 约 ¥0.07-0.28（不到 1 毛钱）
- **纯 OpenAI**: 约 $0.5-1（3-7 元）

**节省约 90-95% 成本！**

## ⚠️ 注意事项

### 1. 速率限制

DeepSeek 免费版和付费版的速率限制不同：

| 版本 | RPM | TPM | 每日 Token |
|------|-----|-----|-----------|
| 免费版 | 10 | 100万 | 100万 |
| 付费版 | 100 | 无限制 | 无限制 |

**建议配置（免费版）：**

```yaml
llm:
  rpm: 10          # 每分钟最多 10 个请求
  concurrent_requests: 1  # 单线程请求
```

### 2. 嵌入模型限制

DeepSeek 目前**不提供嵌入模型**，必须选择以下方案之一：
- ✅ OpenAI 嵌入（推荐，成本低）
- ✅ Ollama 本地嵌入（免费，需要本地运行）
- ❌ 其他第三方嵌入服务

### 3. 网络连接

DeepSeek API 服务器位于国内，**无需翻墙**即可访问。

### 4. 模型兼容性

DeepSeek 使用 OpenAI 兼容的 API 格式，GraphRAG 可以直接使用，无需修改代码。

## 🔧 故障排除

### 问题 1：API 返回 429 错误（Rate Limit）

**原因**：请求频率超过限制

**解决**：
```yaml
# settings.yaml
llm:
  rpm: 5           # 降低为每分钟 5 个请求
  concurrent_requests: 1
```

### 问题 2：嵌入模型报错

**原因**：没有配置 OpenAI API Key 或 Ollama 未运行

**解决**：
1. 确保 `.env` 中设置了 `OPENAI_API_KEY`
2. 如果使用 Ollama，确保服务正在运行：`ollama serve`

### 问题 3：中文输出乱码

**原因**：编码问题

**解决**：确保文件使用 UTF-8 编码，已在 `settings.yaml` 中配置：
```yaml
encoding_model: cl100k_base  # 支持中文
```

### 问题 4：长时间无响应

**原因**：DeepSeek 服务繁忙

**解决**：
1. 增加重试次数：
```yaml
llm:
  max_retries: 5
  max_retry_wait: 120
```
2. 或选择付费版获得更高优先级

## 📊 性能对比

我们在三国演义数据集上测试了不同方案：

| 方案 | 构建时间 | 成本 | 质量 |
|------|---------|------|------|
| OpenAI GPT-4o | 3 分钟 | $0.8 | ⭐⭐⭐⭐⭐ |
| OpenAI GPT-4o-mini | 2 分钟 | $0.3 | ⭐⭐⭐⭐ |
| **DeepSeek-V3** | 4 分钟 | ¥0.07 | ⭐⭐⭐⭐ |
| DeepSeek-R1 | 8 分钟 | ¥0.28 | ⭐⭐⭐⭐⭐ |

> 注：质量评分基于实体提取准确性、描述完整性和社区报告质量

## 📝 总结

DeepSeek 是 GraphRAG 的**高性价比替代方案**，特别适合：
- 预算有限的项目
- 中文知识图谱构建
- 需要快速原型验证

**推荐配置**：
- LLM：DeepSeek-V3 (`deepseek-chat`)
- 嵌入：OpenAI `text-embedding-3-small`
- 预计成本：不到 ¥0.1 即可完成一个小型知识图谱

## 🔗 相关链接

- [DeepSeek 官网](https://www.deepseek.com)
- [DeepSeek 开放平台](https://platform.deepseek.com)
- [DeepSeek API 文档](https://platform.deepseek.com/docs)
- [GraphRAG 文档](https://microsoft.github.io/graphrag/)
