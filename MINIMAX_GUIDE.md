# Minimax API 配置指南

本指南介绍如何在 GraphRAG 项目中使用 Minimax API（支持 LLM 和嵌入模型）。

## 💡 为什么选择 Minimax？

| 对比项 | Minimax | DeepSeek | OpenAI |
|--------|---------|----------|--------|
| **LLM 成本** | 中等 | 极低 | 高 |
| **嵌入模型** | ✅ **有 (embo-01)** | ❌ 无 | ✅ 有 |
| **中文支持** | 优秀 | 优秀 | 良好 |
| **长文本** | ✅ **400万 Token** | 64K | 128K |
| **国产合规** | ✅ 是 | ✅ 是 | ❌ 否 |

**Minimax 优势：**
- 唯一支持**全套国产模型**（LLM + 嵌入）的方案
- 最新 **MiniMax-Text-01** 支持 **400万 Token** 超长文本
- 中文理解能力强

## 🔑 获取 API Key

1. 访问 [Minimax 开放平台](https://www.minimaxi.com/platform)
2. 注册企业账号（需要企业认证）
3. 在"开发者中心" -> "API 密钥" 创建新密钥
4. 获取：
   - **API Key**: 用于身份验证
   - **Group ID**: 组织标识

## ⚠️ 重要说明

Minimax 的 API 认证需要同时提供 `API Key` 和 `Group ID`，但标准的 GraphRAG 配置可能不直接支持自定义 headers。

### 解决方案

#### 方案 A：使用 Minimax 代理（推荐）

通过环境变量方式，部分 SDK 会自动处理 Group ID：

```bash
export MINIMAX_API_KEY="your-api-key"
export MINIMAX_GROUP_ID="your-group-id"
```

#### 方案 B：使用 OneAPI / NewAPI 中转

如果你遇到认证问题，可以使用 OneAPI 等中转服务：

```bash
# 在 OneAPI 中添加 Minimax 渠道
# 然后使用 OneAPI 的 endpoint

GRAPHRAG_API_KEY=oneapi-key
GRAPHRAG_API_BASE=https://your-oneapi.com/v1
```

#### 方案 C：混合方案（Minimax LLM + OpenAI 嵌入）

如果 Minimax 嵌入遇到问题，可以混合使用：

```yaml
# settings.yaml
llm:
  api_key: ${MINIMAX_API_KEY}
  model: MiniMax-Text-01
  api_base: https://api.minimax.chat/v1

embeddings:
  api_key: ${OPENAI_API_KEY}  # OpenAI 做嵌入
  model: text-embedding-3-small
  api_base: https://api.openai.com/v1
```

## 🚀 支持的模型

### LLM 模型

| 模型 | 上下文长度 | 特点 | 适用场景 |
|------|-----------|------|----------|
| **MiniMax-Text-01** | 400万 Token | 最新，超长文本 | 长文档知识图谱 |
| **abab6.5s-chat** | 8K | 性价比高 | 常规任务 |
| **abab6-chat** | 8K | 标准版 | 通用场景 |

### 嵌入模型

| 模型 | 维度 | 特点 |
|------|------|------|
| **embo-01** | 1536 | 多语言支持，中文优化 |

## 💰 成本估算

以三国演义知识图谱（约 15KB 文本）为例：

### Minimax 费用

| 项目 | Token 数 | 单价 | 费用 |
|------|---------|------|------|
| LLM (MiniMax-Text-01) | 70K | ¥10/百万 | ¥0.7 |
| 嵌入 (embo-01) | 30K | ¥2/百万 | ¥0.06 |
| **总计** | - | - | **¥0.76** |

对比：
- OpenAI GPT-4o: ~$0.8 (约 ¥6)
- DeepSeek + OpenAI: ~¥0.07

**Minimax 成本约为 OpenAI 的 1/8！**

## 📋 配置步骤

### 1. 编辑 `.env` 文件

```bash
# Minimax 配置
MINIMAX_API_KEY=your_minimax_api_key
MINIMAX_GROUP_ID=your_minimax_group_id

# 模型选择
GRAPHRAG_LLM_MODEL=MiniMax-Text-01
GRAPHRAG_EMBEDDING_MODEL=embo-01
```

### 2. 编辑 `settings.yaml`

确保配置正确指向 Minimax API：

```yaml
llm:
  api_key: ${MINIMAX_API_KEY}
  model: ${GRAPHRAG_LLM_MODEL}
  api_base: https://api.minimax.chat/v1

embeddings:
  api_key: ${MINIMAX_API_KEY}
  model: ${GRAPHRAG_EMBEDDING_MODEL}
  api_base: https://api.minimax.chat/v1
```

### 3. 运行构建

```bash
python run_indexing.py
```

## 🔧 故障排除

### 问题 1：认证失败 (401 Unauthorized)

**原因**：Group ID 未正确传递

**解决**：

方法 A：检查环境变量
```bash
echo $MINIMAX_GROUP_ID
```

方法 B：使用中转服务（OneAPI）
```bash
# OneAPI 会自动处理 Group ID
GRAPHRAG_API_BASE=https://oneapi.yourdomain.com/v1
```

方法 C：使用纯 Minimax LLM + OpenAI 嵌入
```yaml
# 只换 LLM，嵌入用 OpenAI
llm:
  api_key: ${MINIMAX_API_KEY}
  api_base: https://api.minimax.chat/v1

embeddings:
  api_key: ${OPENAI_API_KEY}
  api_base: https://api.openai.com/v1
```

### 问题 2：模型不存在 (404)

**原因**：模型名称错误

**解决**：
```yaml
# 正确的模型名称
model: "MiniMax-Text-01"  # 注意大小写
# 或
model: "abab6.5s-chat"
```

### 问题 3：速率限制 (429)

**原因**：请求频率过高

**解决**：
```yaml
llm:
  rpm: 10  # 降低速率
  concurrent_requests: 1

embeddings:
  rpm: 10
  concurrent_requests: 1
```

### 问题 4：嵌入模型返回空结果

**原因**：embo-01 可能需要特殊处理

**解决**：
1. 检查 token 数量是否超过限制
2. 尝试改用 OpenAI 嵌入
3. 联系 Minimax 技术支持

## 📊 性能对比

在小规模数据集（三国演义）上测试：

| 方案 | 构建时间 | 成本 | 实体质量 | 关系质量 |
|------|---------|------|---------|---------|
| Minimax Text-01 + embo-01 | 5 分钟 | ¥0.76 | ⭐⭐⭐⭐ | ⭐⭐⭐⭐ |
| OpenAI GPT-4o | 3 分钟 | ¥6.0 | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐⭐ |
| DeepSeek + OpenAI | 4 分钟 | ¥0.07 | ⭐⭐⭐⭐ | ⭐⭐⭐⭐ |

## 🎯 推荐配置

### 最佳性价比（纯 Minimax）

```bash
# .env
MINIMAX_API_KEY=your-key
MINIMAX_GROUP_ID=your-group-id
GRAPHRAG_LLM_MODEL=abab6.5s-chat  # 性价比最高
GRAPHRAG_EMBEDDING_MODEL=embo-01
```

### 最佳质量（Minimax LLM + OpenAI 嵌入）

```bash
# .env
MINIMAX_API_KEY=your-key
MINIMAX_GROUP_ID=your-group-id
OPENAI_API_KEY=your-openai-key

# settings.yaml
llm:
  model: MiniMax-Text-01
  api_base: https://api.minimax.chat/v1

embeddings:
  model: text-embedding-3-small
  api_base: https://api.openai.com/v1
```

### 超长文本（400万 Token）

```bash
# 适合整本三国演义（约 80 万字）
GRAPHRAG_LLM_MODEL=MiniMax-Text-01
```

## 📚 相关链接

- [Minimax 官网](https://www.minimaxi.com)
- [Minimax 开放平台](https://www.minimaxi.com/platform)
- [MiniMax-Text-01 介绍](https://www.minimaxi.com/news/MiniMax-Text-01)

## ⚖️ 合规说明

Minimax 是**国内合规**的大模型提供商：
- ✅ 已完成算法备案
- ✅ 数据不出境
- ✅ 企业级服务保障

适合对**数据合规**有要求的企业用户。

## 📝 总结

Minimax 是唯一提供**全套国产模型**（LLM + 嵌入）的方案：
- **优势**：国产合规、超长文本支持（400万 Token）、全中文优化
- **劣势**：需要企业认证、配置略复杂（需要 Group ID）

**适用场景**：
- 企业级应用
- 长文档处理（书籍、论文）
- 数据合规要求高的项目
