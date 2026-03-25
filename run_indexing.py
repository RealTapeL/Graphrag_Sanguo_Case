#!/usr/bin/env python3
"""
三国演义知识图谱构建脚本
使用 GraphRAG 构建三国人物关系知识图谱
"""

import os
import sys
import asyncio
import logging
from pathlib import Path
from datetime import datetime

# 自动加载 .env 文件
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    # 如果没有安装 python-dotenv，手动读取 .env
    env_path = Path('.env')
    if env_path.exists():
        with open(env_path, 'r') as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith('#') and '=' in line:
                    key, value = line.split('=', 1)
                    os.environ.setdefault(key, value)

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('logs/indexing-engine.log', encoding='utf-8'),
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger(__name__)


def check_environment():
    """检查环境配置"""
    logger.info("=" * 60)
    logger.info("GraphRAG 三国演义知识图谱构建")
    logger.info("=" * 60)
    
    # 检查 API 密钥
    api_key = os.getenv('GRAPHRAG_API_KEY', '')
    if not api_key or api_key == 'your_openai_api_key_here':
        logger.error("错误: 请设置 GRAPHRAG_API_KEY 环境变量")
        logger.error("请编辑 .env 文件，填入您的 OpenAI API 密钥")
        return False
    
    # 检查输入文件
    input_file = Path('input/three_kingdoms.txt')
    if not input_file.exists():
        logger.error(f"错误: 输入文件不存在: {input_file}")
        return False
    
    logger.info(f"✓ 输入文件: {input_file.absolute()}")
    logger.info(f"✓ 文件大小: {input_file.stat().st_size} bytes")
    
    # 创建必要目录
    dirs = ['output', 'cache', 'logs']
    for d in dirs:
        Path(d).mkdir(parents=True, exist_ok=True)
        logger.info(f"✓ 目录创建/确认: {d}/")
    
    return True


async def run_graphrag_index():
    """运行 GraphRAG 索引流程"""
    try:
        # 延迟导入，确保环境检查通过
        from graphrag.api.index import build_index
        from graphrag.config.load_config import load_config
        
        logger.info("\n" + "=" * 60)
        logger.info("开始构建知识图谱...")
        logger.info("=" * 60)
        
        start_time = datetime.now()
        
        # 加载配置
        config = load_config(root_dir='.')
        logger.info("✓ 配置加载完成")
        
        # 运行索引
        result = await build_index(config=config)
        
        end_time = datetime.now()
        duration = (end_time - start_time).total_seconds()
        
        logger.info("\n" + "=" * 60)
        logger.info("知识图谱构建完成!")
        logger.info(f"总耗时: {duration:.2f} 秒")
        logger.info("=" * 60)
        
        return result
        
    except ImportError as e:
        logger.error(f"导入错误: {e}")
        logger.error("请确保已安装 graphrag: pip install graphrag")
        return None
    except Exception as e:
        logger.error(f"构建过程出错: {e}")
        import traceback
        logger.error(traceback.format_exc())
        return None


def print_results_summary():
    """打印结果摘要"""
    output_dir = Path('output')
    
    logger.info("\n" + "=" * 60)
    logger.info("生成的文件列表")
    logger.info("=" * 60)
    
    expected_files = [
        ('documents.parquet', '文档表'),
        ('text_units.parquet', '文本单元表'),
        ('entities.parquet', '实体表'),
        ('relationships.parquet', '关系表'),
        ('communities.parquet', '社区表'),
        ('community_reports.parquet', '社区报告表'),
    ]
    
    for filename, description in expected_files:
        filepath = output_dir / filename
        if filepath.exists():
            size = filepath.stat().st_size
            logger.info(f"✓ {filename:30s} ({description}) - {size:,} bytes")
        else:
            logger.warning(f"✗ {filename:30s} ({description}) - 未生成")
    
    # 检查向量数据库
    lancedb_dir = output_dir / 'lancedb'
    if lancedb_dir.exists():
        logger.info(f"\n✓ 向量数据库目录: {lancedb_dir.absolute()}")
        for subdir in lancedb_dir.iterdir():
            if subdir.is_dir():
                logger.info(f"  - {subdir.name}/")


def main():
    """主函数"""
    # 检查环境
    if not check_environment():
        logger.error("环境检查未通过，请修复后重试")
        sys.exit(1)
    
    # 运行索引
    result = asyncio.run(run_graphrag_index())
    
    if result:
        print_results_summary()
        logger.info("\n✅ 知识图谱构建成功！")
        logger.info("\n下一步建议:")
        logger.info("  1. 运行查询: python run_query.py")
        logger.info("  2. 可视化: python visualize_graph.py")
    else:
        logger.error("\n❌ 知识图谱构建失败")
        sys.exit(1)


if __name__ == '__main__':
    main()
