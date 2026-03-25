#!/usr/bin/env python3
"""
GraphRAG 知识图谱完整构建脚本
整合实体抽取、索引构建、查询等功能
"""

import os
import sys
import subprocess
from pathlib import Path
from datetime import datetime

# ===================== 环境设置 =====================
def setup_env():
    """加载环境变量"""
    env_path = Path('.env')
    if env_path.exists():
        with open(env_path, 'r') as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith('#') and '=' in line:
                    key, value = line.split('=', 1)
                    os.environ[key] = value
        return True
    return False

def check_api_keys():
    """检查 API 密钥配置"""
    api_key = os.getenv('GRAPHRAG_API_KEY', '')
    zhipu_key = os.getenv('ZHIPU_API_KEY', '')
    
    issues = []
    if not api_key or api_key.startswith('your_') or len(api_key) < 20:
        issues.append("GRAPHRAG_API_KEY (DeepSeek)")
    if not zhipu_key or zhipu_key.startswith('your_') or len(zhipu_key) < 20:
        issues.append("ZHIPU_API_KEY (智谱AI)")
    
    return issues

# ===================== 构建流程 =====================
def run_command(cmd, description, timeout=600):
    """运行命令并显示进度"""
    print(f"\n{'='*70}")
    print(f"🚀 {description}")
    print(f"{'='*70}")
    print(f"命令: {cmd[:100]}...")
    
    try:
        result = subprocess.run(
            cmd,
            shell=True,
            capture_output=False,
            text=True,
            timeout=timeout
        )
        return result.returncode == 0
    except subprocess.TimeoutExpired:
        print(f"⏱️  命令超时（{timeout}秒）")
        return False
    except Exception as e:
        print(f"❌ 执行错误: {e}")
        return False

def run_extraction():
    """步骤 1: 运行实体抽取"""
    print("\n" + "="*70)
    print("📚 步骤 1/3: 实体抽取（使用 DeepSeek API）")
    print("="*70)
    
    if Path('output/extracted_entities.json').exists():
        print("检测到已存在的实体文件，跳过抽取...")
        return True
    
    cmd = "./sanguo/bin/python extract_entities.py"
    return run_command(cmd, "从文本中提取实体和关系", timeout=180)

def build_index():
    """步骤 2: 构建知识图谱索引"""
    print("\n" + "="*70)
    print("🔨 步骤 2/3: 构建知识图谱索引")
    print("="*70)
    
    # 方案 A: 使用 graphrag CLI
    graphrag_cli = "./sanguo/bin/graphrag index"
    
    # 加载环境变量并运行
    cmd = f"set -a && source .env 2>/dev/null || export $(cat .env | grep -v '^#' | xargs) && {graphrag_cli}"
    
    return run_command(cmd, "构建完整知识图谱（预计需要 5-10 分钟）", timeout=900)

def check_outputs():
    """步骤 3: 检查输出文件"""
    print("\n" + "="*70)
    print("📋 步骤 3/3: 检查输出文件")
    print("="*70)
    
    output_dir = Path('output')
    if not output_dir.exists():
        print("❌ output 目录不存在")
        return False
    
    files = {
        'documents.parquet': '文档表',
        'text_units.parquet': '文本单元',
        'entities.parquet': '实体表（核心）',
        'relationships.parquet': '关系表（核心）',
        'communities.parquet': '社区表',
        'community_reports.parquet': '社区报告',
    }
    
    all_ok = True
    print("\n📁 生成文件检查:")
    for filename, desc in files.items():
        path = output_dir / filename
        if path.exists():
            size = path.stat().st_size
            print(f"   ✅ {filename:35s} {size:>10,} bytes  ({desc})")
        else:
            print(f"   ❌ {filename:35s} {'缺失':>10s}          ({desc})")
            all_ok = False
    
    # 检查 LanceDB
    lancedb = output_dir / 'lancedb'
    if lancedb.exists():
        print(f"   ✅ {'lancedb/':35s} {'目录':>10s}          (向量数据库)")
    else:
        print(f"   ⚠️  {'lancedb/':35s} {'不存在':>10s}          (向量数据库)")
    
    return all_ok

# ===================== 主程序 =====================
def main():
    """主入口"""
    print("\n" + "="*70)
    print("🌟 GraphRAG 三国演义知识图谱构建")
    print("="*70)
    print(f"开始时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    # 检查环境
    if not setup_env():
        print("❌ 错误: 找不到 .env 文件")
        return 1
    
    issues = check_api_keys()
    if issues:
        print("❌ 错误: 以下 API 密钥未正确配置:")
        for issue in issues:
            print(f"   - {issue}")
        print("\n请编辑 .env 文件填入正确的 API 密钥")
        return 1
    
    print("✅ API 密钥配置检查通过")
    
    # 创建目录
    for d in ['output', 'cache', 'logs', 'input']:
        Path(d).mkdir(exist_ok=True)
    
    # 检查输入文件
    if not Path('input/three_kingdoms.txt').exists():
        print("❌ 错误: 找不到 input/three_kingdoms.txt")
        return 1
    
    # 执行构建流程
    success = True
    
    # 步骤 1: 实体抽取
    if not run_extraction():
        print("⚠️  实体抽取步骤未完成（但 GraphRAG 会自己处理）")
    
    # 步骤 2: 构建索引
    if not build_index():
        print("\n❌ 知识图谱构建失败")
        print("\n排查建议:")
        print("  1. 检查 logs/ 目录下的日志文件")
        print("  2. 确认 API 密钥有效且有足够额度")
        print("  3. 查看网络连接是否正常")
        return 1
    
    # 步骤 3: 检查输出
    if not check_outputs():
        print("\n⚠️  部分文件未生成，可能影响后续查询")
    
    # 完成
    print("\n" + "="*70)
    print("🎉 知识图谱构建完成！")
    print("="*70)
    print("\n📖 使用指南:")
    print("   1. 全局查询: ./sanguo/bin/graphrag query --method global '三国的主要人物有哪些？'")
    print("   2. 局部查询: ./sanguo/bin/graphrag query --method local '曹操的生平'")
    print("   3. 查看实体: ./sanguo/bin/python -c \"import pandas as pd; print(pd.read_parquet('output/entities.parquet')[['name','type']].head(20))\"")
    
    print(f"\n结束时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    return 0

if __name__ == '__main__':
    sys.exit(main())
