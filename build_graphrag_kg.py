#!/usr/bin/env python3
"""
完整的 GraphRAG 知识图谱构建脚本
手动注册所有必要的插件
"""

import os
import sys
import asyncio
from pathlib import Path

# 加载环境变量
env_path = Path('.env')
if env_path.exists():
    with open(env_path, 'r') as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith('#') and '=' in line:
                key, value = line.split('=', 1)
                os.environ[key] = value

# 手动注册所有 GraphRAG 插件（关键步骤）
print("正在注册 GraphRAG 插件...")

# 1. 注册 Cache 插件
from graphrag_cache.cache_factory import CacheFactory
from graphrag_cache.memory_cache import MemoryCache
cache_factory = CacheFactory()
cache_factory.register("memory", lambda **kwargs: MemoryCache(**kwargs), scope="singleton")
cache_factory.register("none", lambda **kwargs: MemoryCache(**kwargs), scope="singleton")
cache_factory.register("noop", lambda **kwargs: MemoryCache(**kwargs), scope="singleton")

# 2. 注册 Input 插件
from graphrag_input.input_reader_factory import InputReaderFactory
from graphrag_input.input_reader import InputReader
input_factory = InputReaderFactory()
input_factory.register("text", lambda **kwargs: InputReader(**kwargs), scope="transient")
input_factory.register("csv", lambda **kwargs: InputReader(**kwargs), scope="transient")

# 3. 注册 Storage 插件
from graphrag_storage.storage_factory import StorageFactory
from graphrag_storage.file_storage import FileStorage
storage_factory = StorageFactory()
storage_factory.register("file", lambda **kwargs: FileStorage(**kwargs), scope="singleton")
storage_factory.register("memory", lambda **kwargs: FileStorage(**kwargs), scope="singleton")

# 4. 注册 Completion 插件（最关键）
from graphrag_llm.completion.completion_factory import CompletionFactory
from graphrag_llm.completion.lite_llm_completion import LiteLLMCompletion
completion_factory = CompletionFactory()
completion_factory.register("openai_chat", lambda **kwargs: LiteLLMCompletion(**kwargs), scope="singleton")
completion_factory.register("openai", lambda **kwargs: LiteLLMCompletion(**kwargs), scope="singleton")
completion_factory.register("chat", lambda **kwargs: LiteLLMCompletion(**kwargs), scope="singleton")
completion_factory.register("azure_openai_chat", lambda **kwargs: LiteLLMCompletion(**kwargs), scope="singleton")

# 5. 注册 Embedding 插件
from graphrag_llm.embedding.embedding_factory import EmbeddingFactory
from graphrag_llm.embedding.lite_llm_embedding import LiteLLMEmbedding
embedding_factory = EmbeddingFactory()
embedding_factory.register("openai_embedding", lambda **kwargs: LiteLLMEmbedding(**kwargs), scope="singleton")
embedding_factory.register("openai", lambda **kwargs: LiteLLMEmbedding(**kwargs), scope="singleton")

print(f"✓ 已注册 {len(list(completion_factory.keys()))} 个 completion 策略")
print(f"✓ 已注册 {len(list(embedding_factory.keys()))} 个 embedding 策略")

# 导入 GraphRAG 主流程
from graphrag.config.load_config import load_config
from graphrag.index.run import build_index

async def main():
    """主函数"""
    print("\n" + "="*70)
    print("🌟 GraphRAG 知识图谱构建")
    print("="*70)
    
    # 检查环境变量
    required_vars = ['GRAPHRAG_API_KEY', 'ZHIPU_API_KEY']
    for var in required_vars:
        value = os.getenv(var, '')
        if not value or value.startswith('your_') or len(value) < 20:
            print(f"❌ 错误: {var} 未正确配置")
            return 1
    
    print("✓ 环境变量检查通过")
    
    try:
        # 加载配置
        print("\n📋 加载配置...")
        config = load_config(root_dir='.')
        print("✓ 配置加载成功")
        
        # 构建索引
        print("\n🔨 开始构建知识图谱...")
        print("   这个过程可能需要 5-15 分钟，请耐心等待...")
        print("-"*70)
        
        result = await build_index(config=config)
        
        print("\n" + "="*70)
        print("✅ 知识图谱构建完成！")
        print("="*70)
        
        # 检查输出文件
        output_dir = Path('output')
        if output_dir.exists():
            print("\n📁 生成的文件:")
            files = list(output_dir.glob('*.parquet'))
            for f in sorted(files):
                print(f"   • {f.name:<35} {f.stat().st_size:>10,} bytes")
            
            # 检查 lancedb
            lancedb = output_dir / 'lancedb'
            if lancedb.exists():
                print(f"   • lancedb/                           (向量数据库)")
        
        print("\n💡 下一步:")
        print("   运行查询: ./sanguo/bin/graphrag query --method global '三国的主要人物'")
        
        return 0
        
    except Exception as e:
        print(f"\n❌ 构建失败: {e}")
        import traceback
        traceback.print_exc()
        return 1

if __name__ == '__main__':
    sys.exit(asyncio.run(main()))
