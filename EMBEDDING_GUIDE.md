# 国内嵌入模型推荐指南

如果你在使用 Minimax 或 DeepSeek 时遇到配置问题，这里推荐几个**稳定、易用**的国内嵌入模型替代方案。

## 🏆 推荐方案（按优先级排序）

### 方案一：智谱AI Embedding-3（推荐 ⭐⭐⭐⭐⭐）

**优点：**
- ✅ 个人开发者友好（有免费额度）
- ✅ OpenAI 兼容接口（直接可用）
- ✅ 支持自定义维度（256-2048）
- ✅ 中文效果优秀

**获取 API Key：**
1. 访问 [智谱AI开放平台](https://open.bigmodel.cn/)
2. 注册个人账号
3. 在"API Keys"页面创建密钥
4. 新用户有 500万 Token 免费额度

**配置方法：**

```bash
# .env 文件
# LLM 用 DeepSeek（便宜）
GRAPHRAG_API_KEY=your_deepseek_key
GRAPHRAG_LLM_MODEL=deepseek-chat
GRAPHRAG_API_BASE=https://api.deepseek.com

# 嵌入用智谱AI
ZHIPU_API_KEY=your_zhipu_key
GRAPHRAG_EMBEDDING_MODEL=embedding-3
```

```yaml
# settings.yaml
llm:
  api_key: ${GRAPHRAG_API_KEY}
  model: ${GRAPHRAG_LLM_MODEL}
  api_base: ${GRAPHRAG_API_BASE}
  model_provider: openai

embeddings:
  api_key: ${ZHIPU_API_KEY}
  model: ${GRAPHRAG_EMBEDDING_MODEL}
  api_base: https://open.bigmodel.cn/api/paas/v4
  model_provider: openai
```

**成本：**
- 嵌入：¥0.5 / 百万 Token
- 新用户免费额度：500万 Token

---

### 方案二：硅基流动 SiliconFlow（推荐 ⭐⭐⭐⭐）

**优点：**
- ✅ 提供开源模型（免费额度充足）
- ✅ 有 BGE-M3 等优秀中文嵌入模型
- ✅ OpenAI 兼容接口
- ✅ 无需申请，注册即用

**推荐模型：**
| 模型 | 维度 | 特点 | 价格 |
|------|------|------|------|
| **BAAI/bge-m3** | 1024 | 效果最好，多语言 | ¥0.5/百万 |
| **BAAI/bge-large-zh-v1.5** | 1024 | 中文专用 | ¥0.5/百万 |
| **nomic-embed-text-v1.5** | 768 | 轻量快速 | ¥0.3/百万 |

**获取 API Key：**
1. 访问 [硅基流动](https://cloud.siliconflow.cn/)
2. 注册账号（送 2000万 Token 免费额度）
3. 在"API 密钥"页面创建密钥

**配置方法：**

```bash
# .env 文件
# LLM 用 DeepSeek
GRAPHRAG_API_KEY=your_deepseek_key
GRAPHRAG_LLM_MODEL=deepseek-chat
GRAPHRAG_API_BASE=https://api.deepseek.com

# 嵌入用硅基流动
SILICONFLOW_API_KEY=your_siliconflow_key
GRAPHRAG_EMBEDDING_MODEL=BAAI/bge-m3
```

```yaml
# settings.yaml
llm:
  api_key: ${GRAPHRAG_API_KEY}
  model: ${GRAPHRAG_LLM_MODEL}
  api_base: ${GRAPHRAG_API_BASE}
  model_provider: openai

embeddings:
  api_key: ${SILICONFLOW_API_KEY}
  model: ${GRAPHRAG_EMBEDDING_MODEL}
  api_base: https://api.siliconflow.cn/v1
  model_provider: openai
```

**成本：**
- BGE-M3：¥0.5 / 百万 Token
- 新用户免费额度：2000万 Token（足够用很久）

---

### 方案三：百度文心一言 Embedding-V1

**优点：**
- ✅ 百度出品，中文效果好
- ✅ 企业级稳定

**缺点：**
- ❌ 需要企业认证（个人难申请）
- ❌ 接口格式需要适配

**适合：**企业用户，有百度千帆平台账号

---

### 方案四：本地运行 Ollama（完全免费）

**优点：**
- ✅ 完全免费
- ✅ 无需网络（离线可用）
- ✅ 数据隐私安全

**缺点：**
- ❌ 需要本地 GPU/CPU 资源
- ❌ 首次下载模型较慢

**推荐模型：**
- `nomic-embed-text`（轻量，效果好）
- `mxbai-embed-large`（效果更好，需要 4GB+ 内存）

**安装使用：**

```bash
# 1. 安装 Ollama
# macOS/Linux:
curl -fsSL https://ollama.com/install.sh | sh

# Windows: 下载安装包 https://ollama.com/download

# 2. 下载嵌入模型
ollama pull nomic-embed-text

# 3. 启动 Ollama 服务
ollama serve
```

**配置方法：**

```bash
# .env 文件
GRAPHRAG_API_KEY=your_deepseek_key
GRAPHRAG_LLM_MODEL=deepseek-chat
GRAPHRAG_API_BASE=https://api.deepseek.com

# 本地嵌入
GRAPHRAG_EMBEDDING_MODEL=nomic-embed-text
GRAPHRAG_EMBEDDING_API_BASE=http://localhost:11434
```

```yaml
# settings.yaml
llm:
  api_key: ${GRAPHRAG_API_KEY}
  model: ${GRAPHRAG_LLM_MODEL}
  api_base: ${GRAPHRAG_API_BASE}

embeddings:
  api_key: ollama  # Ollama 不需要 API key
  model: ${GRAPHRAG_EMBEDDING_MODEL}
  api_base: ${GRAPHRAG_EMBEDDING_API_BASE}/v1
  model_provider: openai
```

---

## 📊 方案对比

| 方案 | LLM | 嵌入模型 | 成本 | 难度 | 推荐度 |
|------|-----|---------|------|------|--------|
| **智谱AI** | DeepSeek | embedding-3 | ¥0.07+ | ⭐ 简单 | ⭐⭐⭐⭐⭐ |
| **硅基流动** | DeepSeek | BGE-M3 | ¥0.07+ | ⭐ 简单 | ⭐⭐⭐⭐⭐ |
| **纯 DeepSeek** | DeepSeek | 无 | - | ❌ 不可用 | - |
| **纯 Minimax** | Minimax | embo-01 | ¥0.76 | ⭐⭐ 较复杂 | ⭐⭐⭐ |
| **本地 Ollama** | DeepSeek | nomic-embed | ¥0.07 | ⭐⭐ 需配置 | ⭐⭐⭐⭐ |

---

## 🚀 快速配置（推荐方案）

### 最省心的配置：DeepSeek + 智谱AI

```bash
# 1. 获取 API Key
# DeepSeek: https://platform.deepseek.com
# 智谱AI: https://open.bigmodel.cn/

# 2. 编辑 .env
cat > .env << 'EOF'
# DeepSeek LLM
GRAPHRAG_API_KEY=sk-your-deepseek-key
GRAPHRAG_LLM_MODEL=deepseek-chat
GRAPHRAG_API_BASE=https://api.deepseek.com

# 智谱AI Embedding
ZHIPU_API_KEY=your-zhipu-key
GRAPHRAG_EMBEDDING_MODEL=embedding-3
EOF

# 3. 编辑 settings.yaml
```

```yaml
# settings.yaml
llm:
  api_key: ${GRAPHRAG_API_KEY}
  type: chat
  model: ${GRAPHRAG_LLM_MODEL}
  model_provider: openai
  api_base: ${GRAPHRAG_API_BASE}
  concurrent_requests: 2
  rpm: 10

embeddings:
  api_key: ${ZHIPU_API_KEY}
  model: ${GRAPHRAG_EMBEDDING_MODEL}
  model_provider: openai
  api_base: https://open.bigmodel.cn/api/paas/v4
  concurrent_requests: 2
  rpm: 20
```

```bash
# 4. 运行
python run_indexing.py
```

---

## 💡 成本计算

以三国演义项目（15KB 文本）为例：

| 方案 | LLM 成本 | 嵌入成本 | 总计 | 免费额度 |
|------|---------|---------|------|---------|
| DeepSeek + 智谱AI | ¥0.07 | ¥0.01 | **¥0.08** | 智谱 500万 |
| DeepSeek + 硅基流动 | ¥0.07 | ¥0.01 | **¥0.08** | 硅基 2000万 |
| DeepSeek + Ollama | ¥0.07 | ¥0 | **¥0.07** | 无限 |
| OpenAI GPT-4o-mini | $0.3 | $0.01 | **$0.31** | 无 |

**结论：国内方案成本仅为 OpenAI 的 1/20！**

---

## 🔧 故障排除

### 问题 1：智谱AI 返回 401 错误

**原因：** API Key 错误或过期

**解决：**
```bash
# 检查 API Key
curl https://open.bigmodel.cn/api/paas/v4/models \
  -H "Authorization: Bearer your-api-key"
```

### 问题 2：硅基流动模型不存在

**原因：** 模型名称错误

**解决：**
```yaml
# 正确的模型名称
model: "BAAI/bge-m3"  # 注意大小写和斜杠
```

### 问题 3：Ollama 连接失败

**原因：** Ollama 服务未启动

**解决：**
```bash
# 检查 Ollama 状态
ollama list

# 重新启动
ollama serve
```

---

## 📚 相关链接

- [智谱AI 开放平台](https://open.bigmodel.cn/)
- [硅基流动](https://cloud.siliconflow.cn/)
- [Ollama 官网](https://ollama.com)
- [BGE-M3 模型介绍](https://github.com/FlagOpen/FlagEmbedding)

---

## ✅ 总结

**最推荐组合：**
1. **DeepSeek (LLM) + 智谱AI (嵌入)** - 个人开发者首选
2. **DeepSeek (LLM) + 硅基流动 BGE-M3 (嵌入)** - 效果最好
3. **DeepSeek (LLM) + Ollama 本地 (嵌入)** - 完全免费

**避免踩坑：**
- ❌ Minimax 需要企业认证，个人用户不推荐
- ❌ 不要尝试用 DeepSeek 做嵌入（它没有嵌入模型）
- ✅ 智谱AI 和硅基流动都有免费额度，先试用再付费
