#!/usr/bin/env python3
"""
三国演义知识图谱查询脚本
支持 Global Search、Local Search 和 Basic Search
"""

import os
import sys
import asyncio
import argparse
import logging
from pathlib import Path

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


async def global_search(query: str):
    """
    全局搜索 - 适合宏观问题
    例如："三国演义的主要人物有哪些？"、"赤壁之战的背景是什么？"
    """
    try:
        from graphrag.api.query import global_search as gs
        from graphrag.config.load_config import load_config
        
        config = load_config(root_dir='.')
        
        logger.info(f"\n🔍 执行全局搜索: {query}")
        logger.info("-" * 60)
        
        result = await gs(
            config=config,
            query=query,
            response_type="multiple paragraphs"
        )
        
        print(f"\n📊 搜索结果:")
        print(f"{'='*60}")
        print(result.response)
        print(f"{'='*60}")
        print(f"\n📈 统计信息:")
        print(f"  LLM调用次数: {result.llm_calls}")
        print(f"  输入Tokens: {result.prompt_tokens}")
        print(f"  输出Tokens: {result.output_tokens}")
        print(f"  耗时: {result.completion_time:.2f}秒")
        
        return result
        
    except Exception as e:
        logger.error(f"全局搜索出错: {e}")
        import traceback
        logger.error(traceback.format_exc())
        return None


async def local_search(query: str):
    """
    本地搜索 - 适合特定实体问题
    例如："刘备的性格特点是什么？"、"关羽和曹操有什么关系？"
    """
    try:
        from graphrag.api.query import local_search as ls
        from graphrag.config.load_config import load_config
        
        config = load_config(root_dir='.')
        
        logger.info(f"\n🔍 执行本地搜索: {query}")
        logger.info("-" * 60)
        
        result = await ls(
            config=config,
            query=query
        )
        
        print(f"\n📊 搜索结果:")
        print(f"{'='*60}")
        print(result.response)
        print(f"{'='*60}")
        print(f"\n📈 统计信息:")
        print(f"  LLM调用次数: {result.llm_calls}")
        print(f"  输入Tokens: {result.prompt_tokens}")
        print(f"  输出Tokens: {result.output_tokens}")
        print(f"  耗时: {result.completion_time:.2f}秒")
        
        return result
        
    except Exception as e:
        logger.error(f"本地搜索出错: {e}")
        import traceback
        logger.error(traceback.format_exc())
        return None


async def basic_search(query: str):
    """
    基础向量搜索 - 基于语义相似度
    """
    try:
        from graphrag.api.query import basic_search as bs
        from graphrag.config.load_config import load_config
        
        config = load_config(root_dir='.')
        
        logger.info(f"\n🔍 执行基础搜索: {query}")
        logger.info("-" * 60)
        
        result = await bs(
            config=config,
            query=query,
            k=5  # 返回前5个最相关结果
        )
        
        print(f"\n📊 搜索结果:")
        print(f"{'='*60}")
        print(result.response)
        print(f"{'='*60}")
        
        return result
        
    except Exception as e:
        logger.error(f"基础搜索出错: {e}")
        import traceback
        logger.error(traceback.format_exc())
        return None


def list_sample_queries():
    """列出示例查询"""
    print("\n" + "="*60)
    print("💡 示例查询")
    print("="*60)
    
    print("\n【Global Search - 全局搜索】适合宏观问题:")
    global_queries = [
        "三国演义的主要人物有哪些？",
        "赤壁之战的背景和结果是什么？",
        "蜀汉、曹魏、东吴三方势力的特点是什么？",
        "三国演义中的主要战役有哪些？",
    ]
    for i, q in enumerate(global_queries, 1):
        print(f"  {i}. {q}")
    
    print("\n【Local Search - 本地搜索】适合特定人物/关系:")
    local_queries = [
        "刘备的性格特点和主要事迹是什么？",
        "关羽和曹操之间有什么恩怨？",
        "诸葛亮是如何辅佐刘备的？",
        "赵云在长坂坡之战中有什么表现？",
        "张飞的性格特点和结局如何？",
    ]
    for i, q in enumerate(local_queries, 1):
        print(f"  {i}. {q}")
    
    print("\n" + "="*60)


async def main():
    """主函数"""
    parser = argparse.ArgumentParser(
        description='GraphRAG 三国演义知识图谱查询工具',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  # 全局搜索
  python run_query.py --method global --query "三国演义的主要人物有哪些？"
  
  # 本地搜索
  python run_query.py --method local --query "刘备的性格特点是什么？"
  
  # 查看示例查询
  python run_query.py --examples
        """
    )
    
    parser.add_argument(
        '--method', '-m',
        choices=['global', 'local', 'basic'],
        default='global',
        help='搜索方法 (默认: global)'
    )
    
    parser.add_argument(
        '--query', '-q',
        type=str,
        help='查询问题'
    )
    
    parser.add_argument(
        '--examples', '-e',
        action='store_true',
        help='显示示例查询'
    )
    
    args = parser.parse_args()
    
    # 显示示例
    if args.examples:
        list_sample_queries()
        return
    
    # 检查必要参数
    if not args.query:
        print("错误: 请提供查询问题，使用 --query 参数")
        print("或使用 --examples 查看示例查询")
        parser.print_help()
        sys.exit(1)
    
    # 检查环境变量
    api_key = os.getenv('GRAPHRAG_API_KEY', '')
    if not api_key or api_key == 'your_openai_api_key_here'::
        logger.error("错误: 请设置 GRAPHRAG_API_KEY 环境变量")
        logger.error("请编辑 .env 文件，填入您的 OpenAI API 密钥")
        sys.exit(1)
    
    # 执行搜索
    if args.method == 'global':
        await global_search(args.query)
    elif args.method == 'local':
        await local_search(args.query)
    elif args.method == 'basic':
        await basic_search(args.query)


if __name__ == '__main__':
    asyncio.run(main())
