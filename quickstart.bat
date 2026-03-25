@echo off
chcp 65001 >nul
REM GraphRAG 三国演义知识图谱构建 - Windows 快速启动脚本

echo ==========================================
echo 🚀 GraphRAG 三国演义知识图谱构建
echo ==========================================
echo.

REM 检查 Python
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ 错误: 未找到 Python，请先安装 Python 3.10+
    exit /b 1
)

echo ✓ Python 已安装

REM 检查 GraphRAG
echo.
echo 📦 检查 GraphRAG 安装...
python -c "import graphrag" 2>nul
if errorlevel 1 (
    echo ⚠️  GraphRAG 未安装，正在安装...
    pip install graphrag
    echo ✓ GraphRAG 安装完成
) else (
    echo ✓ GraphRAG 已安装
)

REM 检查环境变量
echo.
echo 🔑 检查 API 密钥配置...

if "%GRAPHRAG_API_KEY%"=="" (
    echo ❌ 错误: 未设置 GRAPHRAG_API_KEY 环境变量
    echo.
    echo 请编辑 .env 文件，填入您的 OpenAI API 密钥，
    echo 或者在命令行设置:
    echo   set GRAPHRAG_API_KEY=your_key
    exit /b 1
)

if "%GRAPHRAG_API_KEY%"=="your_openai_api_key_here" (
    echo ❌ 错误: 请修改 .env 文件中的 API 密钥
    exit /b 1
)

echo ✓ API 密钥已配置

REM 创建必要目录
echo.
echo 📁 创建必要目录...
if not exist input mkdir input
if not exist output mkdir output
if not exist cache mkdir cache
if not exist logs mkdir logs
echo ✓ 目录创建完成

REM 检查输入文件
echo.
echo 📄 检查输入文件...
if not exist "input\three_kingdoms.txt" (
    echo ❌ 错误: 输入文件 input\three_kingdoms.txt 不存在
    exit /b 1
)

echo ✓ 输入文件存在

REM 运行索引
echo.
echo ==========================================
echo 🔨 开始构建知识图谱...
echo ==========================================
echo.

python run_indexing.py

if errorlevel 1 (
    echo ❌ 知识图谱构建失败
    exit /b 1
)

REM 生成可视化
echo.
echo ==========================================
echo 📈 生成可视化报告...
echo ==========================================
echo.

python visualize_graph.py

REM 完成
echo.
echo ==========================================
echo ✅ 知识图谱构建完成！
echo ==========================================
echo.
echo 📝 生成的文件:
echo   - output\entities.parquet         (实体表)
echo   - output\relationships.parquet    (关系表)
echo   - output\communities.parquet      (社区表)
echo   - output\community_reports.parquet (社区报告)
echo   - output\entity_list.txt          (实体列表)
echo   - output\relationship_list.txt    (关系列表)
echo   - output\visualizations\          (可视化图表)
echo.
echo 🔍 尝试查询:
echo   python run_query.py --examples
echo.
echo   python run_query.py --method global --query "三国演义的主要人物有哪些？"
echo.
echo   python run_query.py --method local --query "刘备的性格特点是什么？"
echo.

pause
