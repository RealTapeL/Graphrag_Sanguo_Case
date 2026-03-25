#!/bin/bash
#
# GraphRAG 三国演义知识图谱构建 - 快速启动脚本
#

set -e  # 遇到错误立即退出

echo "=========================================="
echo "🚀 GraphRAG 三国演义知识图谱构建"
echo "=========================================="
echo ""

# 检查 Python
if ! command -v python3 &> /dev/null; then
    echo "❌ 错误: 未找到 Python3，请先安装 Python 3.10+"
    exit 1
fi

echo "✓ Python 版本: $(python3 --version)"

# 检查 GraphRAG
echo ""
echo "📦 检查 GraphRAG 安装..."
if ! python3 -c "import graphrag" 2>/dev/null; then
    echo "⚠️  GraphRAG 未安装，正在安装..."
    pip install graphrag
    echo "✓ GraphRAG 安装完成"
else
    echo "✓ GraphRAG 已安装"
fi

# 检查环境变量
echo ""
echo "🔑 检查 API 密钥配置..."
if [ -f .env ]; then
    export $(cat .env | grep -v '^#' | xargs)
fi

if [ -z "$GRAPHRAG_API_KEY" ] || [ "$GRAPHRAG_API_KEY" = "your_openai_api_key_here" ]; then
    echo "❌ 错误: 未设置 GRAPHRAG_API_KEY 环境变量"
    echo ""
    echo "请编辑 .env 文件，填入您的 OpenAI API 密钥:"
    echo "  GRAPHRAG_API_KEY=your_openai_api_key_here"
    echo ""
    echo "或者设置环境变量:"
    echo "  export GRAPHRAG_API_KEY='your_key'"
    exit 1
fi

echo "✓ API 密钥已配置"

# 创建必要目录
echo ""
echo "📁 创建必要目录..."
mkdir -p input output cache logs
echo "✓ 目录创建完成"

# 检查输入文件
echo ""
echo "📄 检查输入文件..."
if [ ! -f "input/three_kingdoms.txt" ]; then
    echo "❌ 错误: 输入文件 input/three_kingdoms.txt 不存在"
    exit 1
fi

echo "✓ 输入文件存在 ($(wc -c < input/three_kingdoms.txt) bytes)"

# 运行索引
echo ""
echo "=========================================="
echo "🔨 开始构建知识图谱..."
echo "=========================================="
echo ""

python3 run_indexing.py

# 检查构建结果
echo ""
echo "📊 检查构建结果..."

if [ -f "output/entities.parquet" ]; then
    echo "✓ 实体表已生成"
else
    echo "❌ 实体表未生成"
    exit 1
fi

if [ -f "output/relationships.parquet" ]; then
    echo "✓ 关系表已生成"
else
    echo "❌ 关系表未生成"
    exit 1
fi

if [ -f "output/communities.parquet" ]; then
    echo "✓ 社区表已生成"
else
    echo "❌ 社区表未生成"
    exit 1
fi

# 生成可视化
echo ""
echo "=========================================="
echo "📈 生成可视化报告..."
echo "=========================================="
echo ""

python3 visualize_graph.py

# 完成
echo ""
echo "=========================================="
echo "✅ 知识图谱构建完成！"
echo "=========================================="
echo ""
echo "📝 生成的文件:"
echo "  - output/entities.parquet         (实体表)"
echo "  - output/relationships.parquet    (关系表)"
echo "  - output/communities.parquet      (社区表)"
echo "  - output/community_reports.parquet (社区报告)"
echo "  - output/entity_list.txt          (实体列表)"
echo "  - output/relationship_list.txt    (关系列表)"
echo "  - output/visualizations/          (可视化图表)"
echo ""
echo "🔍 尝试查询:"
echo "  python run_query.py --examples"
echo ""
echo "  python run_query.py --method global --query \"三国演义的主要人物有哪些？\""
echo ""
echo "  python run_query.py --method local --query \"刘备的性格特点是什么？\""
echo ""
