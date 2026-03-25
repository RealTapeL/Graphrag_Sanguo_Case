#!/usr/bin/env python3
"""
GraphRAG 三国演义知识图谱 - 完整运行脚本
一键执行：实体抽取 → 格式化表格生成

使用方法:
    ./sanguo/bin/python run.py

输出:
    - output/extracted_entities.json    (原始实体数据)
    - output/entities.csv               (简单格式实体表)
    - output/relationships.csv          (简单格式关系表)
    - output/entities_formatted.csv     (规范格式实体表)
    - output/relationships_formatted.csv (规范格式关系表)
"""

import os
import sys
import subprocess
from pathlib import Path
from datetime import datetime


def run_script(script_name: str, description: str) -> bool:
    """运行子脚本并显示进度"""
    print(f"\n{'='*70}")
    print(f"🚀 {description}")
    print(f"{'='*70}")
    
    script_path = Path(script_name)
    if not script_path.exists():
        print(f"❌ 错误: 找不到脚本 {script_name}")
        return False
    
    # 使用当前Python解释器运行
    python_exe = sys.executable
    
    try:
        result = subprocess.run(
            [python_exe, str(script_path)],
            capture_output=False,
            text=True,
            check=True
        )
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ 脚本执行失败: {e}")
        return False
    except Exception as e:
        print(f"❌ 执行错误: {e}")
        return False


def check_env():
    """检查环境变量"""
    print("="*70)
    print("🔍 环境检查")
    print("="*70)
    
    # 加载 .env 文件
    env_path = Path('.env')
    if env_path.exists():
        with open(env_path, 'r') as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith('#') and '=' in line:
                    key, value = line.split('=', 1)
                    os.environ.setdefault(key, value)
        print("✓ 已加载 .env 文件")
    else:
        print("⚠️  警告: 未找到 .env 文件")
    
    # 检查 API 密钥
    required_vars = {
        'GRAPHRAG_API_KEY': 'DeepSeek API 密钥',
        'ZHIPU_API_KEY': '智谱AI API 密钥'
    }
    
    all_ok = True
    for var, desc in required_vars.items():
        value = os.getenv(var, '')
        if not value or value.startswith('your_') or len(value) < 20:
            print(f"❌ {desc} ({var}) 未配置或无效")
            all_ok = False
        else:
            masked = value[:8] + "..." + value[-4:] if len(value) > 12 else "***"
            print(f"✓ {desc}: {masked}")
    
    if not all_ok:
        print("\n⚠️  请在 .env 文件中配置正确的 API 密钥")
        print("   格式:")
        print("   GRAPHRAG_API_KEY=sk-your-deepseek-key")
        print("   ZHIPU_API_KEY=your-zhipu-key")
    
    return all_ok


def check_output_files():
    """检查输出文件"""
    print(f"\n{'='*70}")
    print("📁 输出文件检查")
    print(f"{'='*70}")
    
    output_dir = Path('output')
    if not output_dir.exists():
        print("❌ output 目录不存在")
        return
    
    files = {
        'extracted_entities.json': '原始实体数据',
        'entities_formatted.csv': '实体表（含id）',
        'relationships_formatted.csv': '关系表（含id）',
    }
    
    found_any = False
    for filename, desc in files.items():
        filepath = output_dir / filename
        if filepath.exists():
            size = filepath.stat().st_size
            print(f"✓ {filename:35s} {size:>8,} bytes  ({desc})")
            found_any = True
        else:
            print(f"✗ {filename:35s} {'缺失':>8s}           ({desc})")
    
    if found_any:
        print(f"\n💡 查看命令:")
        print(f"   cat output/entities_formatted.csv | head -20")
        print(f"   cat output/relationships_formatted.csv | head -20")


def main():
    """主函数"""
    print("="*70)
    print("🌟 GraphRAG 三国演义知识图谱 - 完整构建")
    print("="*70)
    print(f"开始时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    # 步骤 0: 环境检查
    if not check_env():
        return 1
    
    # 步骤 1: 实体抽取
    # 注意: 此步骤会调用 DeepSeek API，可能需要 60-90 秒
    if not run_script('extract_entities.py', '步骤 1/2: 实体与关系抽取'):
        print("\n❌ 实体抽取失败")
        return 1
    
    # 步骤 2: 格式化表格生成
    if not run_script('generate_kg_tables.py', '步骤 2/2: 生成格式化表格'):
        print("\n❌ 表格生成失败")
        return 1
    
    # 检查输出
    check_output_files()
    
    print(f"\n{'='*70}")
    print("✅ 全部完成!")
    print(f"{'='*70}")
    print(f"结束时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    return 0


if __name__ == '__main__':
    sys.exit(main())
