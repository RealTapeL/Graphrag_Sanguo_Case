# GraphRAG 三国演义知识图谱构建案例

这是一个使用 Microsoft GraphRAG 构建三国演义人物关系知识图谱的完整示例项目。

> 🎉 **支持多厂商 API** - DeepSeek / Minimax / OpenAI 任选！
> - DeepSeek：成本最低（¥0.07）
> - Minimax：全套国产（LLM + 嵌入），支持 400万 Token 超长文本
> - OpenAI：质量最佳

## 🚀 支持的模型提供商

| 提供商 | 状态 | LLM | 嵌入模型 | 说明 |
|--------|------|-----|---------|------|
| **DeepSeek** | ✅ 推荐 | ✅ | ❌ | 成本极低，需配合其他嵌入模型 |
| **智谱AI** | ✅ 推荐 | ✅ | ✅ **embedding-3** | 个人友好，有免费额度 |
| **硅基流动** | ✅ 推荐 | ❌ | ✅ **BGE-M3** | 开源模型，免费额度充足 |
| **Minimax** | ✅ 支持 | ✅ | ✅ **embo-01** | 全套国产，需企业认证 |
| OpenAI | ✅ 支持 | ✅ | ✅ | 质量最佳 |
| Azure OpenAI | ✅ 支持 | ✅ | ✅ | 企业级服务 |

### 推荐组合

| 组合方案 | LLM | 嵌入模型 | 成本 | 难度 | 推荐度 |
|----------|-----|---------|------|------|--------|
| **DeepSeek + 智谱AI** ⭐ | DeepSeek | 智谱 embedding-3 | ¥0.08 | ⭐ 简单 | ⭐⭐⭐⭐⭐ |
| **DeepSeek + 硅基流动** | DeepSeek | BGE-M3 | ¥0.08 | ⭐ 简单 | ⭐⭐⭐⭐⭐ |
| **DeepSeek + Ollama** | DeepSeek | nomic-embed-text | ¥0.07 | ⭐⭐ 需配置 | ⭐⭐⭐⭐ |
| **纯 Minimax** | Minimax | embo-01 | ¥0.76 | ⭐⭐ 较复杂 | ⭐⭐⭐ |

## 💰 成本对比

以本项目为例（约 15KB 文本）：

| 方案 | 预估成本 | 特点 |
|------|---------|------|
| **DeepSeek-V3 + OpenAI 嵌入** | ¥0.07 | 成本最低 |
| **Minimax (abab6.5s + embo-01)** | ¥0.76 | 全套国产，合规 |
| **Minimax (Text-01 + embo-01)** | ¥0.76 | 400万 Token 长文本 |
| OpenAI GPT-4o-mini | $0.3 (约 2 元) | 速度快 |
| OpenAI GPT-4o | $0.8 (约 6 元) | 质量最高 |

**配置指南：**
- [DeepSeek 配置指南](DEEPSEEK_GUIDE.md) - 最低成本方案
- [Minimax 配置指南](MINIMAX_GUIDE.md) - 全套国产方案

## 📁 项目结构

```
graphrag_sanguo_case/
├── input/                          # 输入数据
│   └── three_kingdoms.txt          # 三国演义文本（已提供）
├── output/                         # 主要输出文件
│   ├── documents.parquet           # 文档表
│   ├── text_units.parquet          # 文本单元表
│   ├── entities.parquet            # 实体表
│   ├── relationships.parquet       # 关系表
│   ├── communities.parquet         # 社区表
│   ├── community_reports.parquet   # 社区报告表
│   ├── covariates.parquet          # 协变量表（可选）
│   ├── graph.graphml               # 图数据（可用 Gephi 可视化）
│   └── lancedb/                    # 向量数据库
│       └── default/                # 存储文本嵌入向量
├── cache/                          # 缓存文件
│   ├── base_text_units.parquet     # 基础文本单元缓存
│   ├── extracted_entities.parquet  # 提取的实体缓存
│   └── extracted_relationships.parquet # 提取的关系缓存
├── logs/                           # 运行日志
│   └── indexing-engine.log         # 索引过程日志
├── .env                            # 环境变量配置
├── settings.yaml                   # GraphRAG 配置文件
├── run_indexing.py                 # 知识图谱构建脚本
├── run_query.py                    # 查询脚本
├── visualize_graph.py              # 可视化脚本
└── README.md                       # 本文件
```

## 🚀 快速开始

### 1. 环境准备

```bash
# 安装 GraphRAG
pip install graphrag

# 可选：安装可视化依赖
pip install matplotlib pandas pyarrow
```

### 2. 配置 API 密钥

#### 方案一：DeepSeek（推荐 - 性价比高）

编辑 `.env` 文件：

```bash
# DeepSeek 配置（LLM）
GRAPHRAG_API_KEY=your_deepseek_api_key_here
GRAPHRAG_LLM_MODEL=deepseek-chat
GRAPHRAG_API_BASE=https://api.deepseek.com

# OpenAI 配置（嵌入模型）
OPENAI_API_KEY=your_openai_api_key_here
GRAPHRAG_EMBEDDING_MODEL=text-embedding-3-small
```

获取 DeepSeek API Key：[DeepSeek 开放平台](https://platform.deepseek.com)

#### 方案二：Minimax（推荐 - 全套国产，支持嵌入模型）

编辑 `.env` 文件：

```bash
# Minimax 配置（LLM + 嵌入）
MINIMAX_API_KEY=your_minimax_api_key_here
MINIMAX_GROUP_ID=your_minimax_group_id_here
GRAPHRAG_LLM_MODEL=MiniMax-Text-01
GRAPHRAG_EMBEDDING_MODEL=embo-01
```

获取 Minimax API Key：[Minimax 开放平台](https://www.minimaxi.com/platform)

> Minimax 是**唯一支持全套国产模型**（LLM + 嵌入）的提供商，
> 最新 **MiniMax-Text-01** 支持 **400万 Token** 超长文本！

#### 方案三：OpenAI

```bash
GRAPHRAG_API_KEY=your_openai_api_key_here
GRAPHRAG_LLM_MODEL=gpt-4o-mini
GRAPHRAG_EMBEDDING_MODEL=text-embedding-3-small
```

#### 环境变量方式

```bash
export GRAPHRAG_API_KEY="your_api_key_here"
```

更多配置选项详见 [DEEPSEEK_GUIDE.md](DEEPSEEK_GUIDE.md)

### 3. 构建知识图谱

```bash
python run_indexing.py
```

构建过程包括：
1. 文本切分（Text Chunking）
2. 实体抽取（Entity Extraction）
3. 关系抽取（Relationship Extraction）
4. 图摘要（Graph Summarization）
5. 社区检测（Community Detection）
6. 社区报告生成（Community Report Generation）
7. 文本嵌入（Text Embedding）

### 4. 查询知识图谱

**全局搜索（适合宏观问题）：**

```bash
python run_query.py --method global --query "三国演义的主要人物有哪些？"
```

**本地搜索（适合特定人物）：**

```bash
python run_query.py --method local --query "刘备的性格特点是什么？"
```

**查看示例查询：**

```bash
python run_query.py --examples
```

### 5. 可视化分析

```bash
python visualize_graph.py
```

生成内容：
- 实体列表（`output/entity_list.txt`）
- 关系列表（`output/relationship_list.txt`）
- 统计图表（`output/visualizations/`）
- 图数据文件（`output/graph.graphml`，可用 Gephi 打开）

## 📊 数据说明

### 输入数据

`input/three_kingdoms.txt` 包含以下内容：
- 第一回：桃园三结义
- 第五回：三英战吕布
- 第三十七回：三顾茅庐
- 第四十一回：赵子龙单骑救主
- 第五十回：关云长义释曹操
- 第八十五回：白帝城托孤
- 第一百零三回：五丈原诸葛禳星

### 实体类型

本项目定义的实体类型：
- **PERSON** - 人物（刘备、曹操、关羽、诸葛亮等）
- **ORGANIZATION** - 组织（蜀汉、曹魏、东吴等）
- **GEO** - 地点（荆州、益州、赤壁等）
- **EVENT** - 事件（赤壁之战、桃园结义等）
- **TITLE** - 称号（丞相、大将军等）

## 🔧 配置说明

### settings.yaml 主要配置

```yaml
# 文本切分
chunks:
  size: 800          # 每块800个token
  overlap: 100       # 重叠100个token

# 图提取
extract_graph:
  entity_types:
    - PERSON
    - ORGANIZATION
    - GEO
    - EVENT
    - TITLE

# 社区检测
cluster_graph:
  max_cluster_size: 10

# 向量存储
vector_store:
  type: lancedb
```

## 💡 示例查询

### Global Search（全局搜索）

适合回答宏观问题，利用社区报告进行总结：

- "三国演义的主要人物有哪些？"
- "赤壁之战的背景和结果是什么？"
- "蜀汉、曹魏、东吴三方势力的特点是什么？"

### Local Search（本地搜索）

适合回答特定人物或关系问题：

- "刘备的性格特点和主要事迹是什么？"
- "关羽和曹操之间有什么恩怨？"
- "诸葛亮是如何辅佐刘备的？"
- "赵云在长坂坡之战中有什么表现？"

## 📈 预期输出

构建完成后，你将获得：

1. **实体表** - 三国人物、地点、事件等实体信息
2. **关系表** - 实体之间的关系（如"刘备-结义-关羽"）
3. **社区表** - 层次化社区结构（人物群落）
4. **社区报告** - 每个社区的摘要报告
5. **向量数据库** - 用于语义搜索的文本嵌入

## 🔍 数据探索

你可以直接使用 Python 读取生成的 Parquet 文件：

```python
import pandas as pd

# 读取实体表
entities = pd.read_parquet('output/entities.parquet')
print(entities[['title', 'type', 'description']])

# 读取关系表
relationships = pd.read_parquet('output/relationships.parquet')
print(relationships[['source', 'target', 'description']])
```

## 🛠️ 故障排除

### API 速率限制

如果遇到速率限制错误，请修改 `settings.yaml`：

```yaml
llm:
  rpm: 10  # 降低每分钟请求数
  concurrent_requests: 1  # 减少并发数
```

### 内存不足

对于小规模测试，可以减小文本块大小：

```yaml
chunks:
  size: 500  # 减小块大小
```

### 缓存问题

如果修改了配置但结果未更新，请清除缓存：

```bash
rm -rf cache/*
```

## 📚 参考资料

- [GraphRAG 官方文档](https://microsoft.github.io/graphrag/)
- [Microsoft Research Blog](https://www.microsoft.com/en-us/research/blog/graphrag-unlocking-llm-discovery-on-narrative-private-data/)
- [GraphRAG Arxiv 论文](https://arxiv.org/pdf/2404.16130)

## 📄 许可证

本项目仅供学习和研究使用。三国演义文本内容来源于公有领域。

## 🙏 致谢

- Microsoft GraphRAG 团队
- OpenAI 提供的大语言模型 API
