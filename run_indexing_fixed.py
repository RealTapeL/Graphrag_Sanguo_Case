#!/usr/bin/env python3
"""
三国演义知识图谱构建脚本 - 修复版
使用 GraphRAG 构建三国人物关系知识图谱
"""

import os
import sys
import asyncio
import logging
from pathlib import Path
from datetime import datetime

# 自动加载 .env 文件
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
    print("   GRAPHRAG_API_KEY=sk-your-actual-deepseek-key")
    print("   ZHIPU_API_KEY=your-actual-zhipu-key")
    sys.exit(1)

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


# 手动注册 GraphRAG 插件
def register_plugins():
    """手动注册 GraphRAG 所需的 input readers, storage, cache 和 completion"""
    try:
        # 注册 input readers
        from graphrag_input.input_reader_factory import InputReaderFactory
        from graphrag_input.text import TextFileReader
        
        factory = InputReaderFactory()
        factory.register('file', TextFileReader)
        factory.register('text', TextFileReader)
        
        # 注册 storage
        from graphrag_storage.storage_factory import StorageFactory
        from graphrag_storage.file_storage import FileStorage
        
        storage_factory = StorageFactory()
        storage_factory.register('file', FileStorage)
        
        # 注册 cache
        from graphrag_cache.cache_factory import CacheFactory
        from graphrag_cache.json_cache import JsonCache
        
        cache_factory = CacheFactory()
        cache_factory.register('file', JsonCache)
        
        # 注册 completion (LLM)
        from graphrag_llm.completion.completion_factory import CompletionFactory
        from graphrag_llm.completion.lite_llm_completion import LiteLLMCompletion
        
        completion_factory = CompletionFactory()
        completion_factory.register('chat', LiteLLMCompletion)
        
        # 注册 embedding
        from graphrag_llm.embedding.embedding_factory import EmbeddingFactory
        from graphrag_llm.embedding.lite_llm_embedding import LiteLLMEmbedding
        
        embedding_factory = EmbeddingFactory()
        embedding_factory.register('openai', LiteLLMEmbedding)
        
        logger.info("✓ 插件注册完成")
        return True
    except Exception as e:
        logger.error(f"插件注册失败: {e}")
        import traceback
        logger.error(traceback.format_exc())
        return False


async def run_graphrag_index():
    """运行 GraphRAG 索引流程"""
    try:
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


def main():
    """主函数"""
    print("=" * 60)
    print("🔨 GraphRAG 三国演义知识图谱构建")
    print("=" * 60)
    
    # 创建必要目录
    for d in ['output', 'cache', 'logs']:
        Path(d).mkdir(parents=True, exist_ok=True)
    
    # 注册插件
    if not register_plugins():
        print("❌ 插件注册失败")
        print("\n建议：尝试直接使用 graphrag 命令行工具")
        print("  1. 确保环境变量已加载: export \$(cat .env | grep -v '^#' | xargs)")
        print("  2. 运行: ./sanguo/bin/graphrag index")
        return
    
    # 运行索引
    result = asyncio.run(run_graphrag_index())
    
    if result:
        print_results_summary()
        print("\n✅ 知识图谱构建成功！")
    else:
        print("\n❌ 知识图谱构建失败")


if __name__ == '__main__':
    main()
