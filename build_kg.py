#!/usr/bin/env python3
"""
完整的知识图谱构建脚本
使用 GraphRAG 从文本构建知识图谱
"""

import os
import sys
import asyncio
import subprocess
from pathlib import Path
from datetime import datetime

# 加载环境变量
env_path = Path('.env')
if env_path.exists():
    with open(env_path, 'r') as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith('#') and '=' in line:
                key, value = line.split('=', 1)
                os.environ.setdefault(key, value)

# 检查 API 密钥
if os.getenv('GRAPHRAG_API_KEY', '').startswith('your_'):
    print("❌ 错误: 请编辑 .env 文件，填入实际的 API 密钥")
    sys.exit(1)

def run_command(cmd, description):
    """运行命令并显示进度"""
    print(f"\n{'='*60}")
    print(f"🔨 {description}")
    print(f"{'='*60}")
    
    process = subprocess.Popen(
        cmd,
        shell=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        bufsize=1
    )
    
    # 实时输出日志
    for line in process.stdout:
        print(line, end='')
    
    process.wait()
    return process.returncode == 0


def check_output_files():
    """检查生成的文件"""
    output_dir = Path('output')
    
    print(f"\n{'='*60}")
    print("📁 生成的文件检查")
    print(f"{'='*60}")
    
    expected_files = [
        ('documents.parquet', '文档表'),
        ('text_units.parquet', '文本单元表'),
        ('entities.parquet', '实体表'),
        ('relationships.parquet', '关系表'),
        ('communities.parquet', '社区表'),
        ('community_reports.parquet', '社区报告表'),
    ]
    
    all_exist = True
    for filename, description in expected_files:
        filepath = output_dir / filename
        if filepath.exists():
            size = filepath.stat().st_size
            print(f"✓ {filename:30s} ({description}) - {size:,} bytes")
        else:
            print(f"✗ {filename:30s} ({description}) - 未生成")
            all_exist = False
    
    # 检查向量数据库
    lancedb_dir = output_dir / 'lancedb'
    if lancedb_dir.exists():
        print(f"✓ lancedb/                       (向量数据库)")
        for subdir in lancedb_dir.iterdir():
            if subdir.is_dir():
                print(f"  - {subdir.name}/")
    
    return all_exist


def main():
    """主函数"""
    print("="*60)
    print("🚀 GraphRAG 知识图谱构建")
    print("="*60)
    print(f"开始时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    # 创建必要目录
    for d in ['output', 'cache', 'logs']:
        Path(d).mkdir(parents=True, exist_ok=True)
    
    # 方案一：使用 graphrag 命令行（推荐）
    print("\n使用 graphrag 命令行工具构建...")
    
    # 设置环境变量并运行
    env_cmd = "export $(cat .env | grep -v '^#' | xargs) && "
    
    # 使用虚拟环境中的 graphrag
    graphrag_cmd = "./sanguo/bin/graphrag index"
    
    success = run_command(
        env_cmd + graphrag_cmd,
        "构建知识图谱（这可能需要 5-10 分钟）"
    )
    
    if success:
        print(f"\n{'='*60}")
        print("✅ 知识图谱构建完成！")
        print(f"{'='*60}")
        
        check_output_files()
        
        print(f"\n{'='*60}")
        print("💡 下一步建议:")
        print(f"{'='*60}")
        print("  1. 运行查询: ./sanguo/bin/python run_query.py")
        print("  2. 可视化分析: ./sanguo/bin/python visualize_graph.py")
        print(f"\n结束时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    else:
        print(f"\n{'='*60}")
        print("❌ 构建失败")
        print(f"{'='*60}")
        print("\n请检查日志: logs/indexing-engine.log")


if __name__ == '__main__':
    main()
