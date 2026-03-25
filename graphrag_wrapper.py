#!/usr/bin/env python3
"""
GraphRAG CLI 包装器 - 预加载插件注册
"""

import sys
import os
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

# 注册所有插件
print("正在注册 GraphRAG 插件...", file=sys.stderr)

from graphrag_cache.cache_factory import CacheFactory
from graphrag_cache.memory_cache import MemoryCache
cache_factory = CacheFactory()
cache_factory.register("memory", lambda **kwargs: MemoryCache(**kwargs), scope="singleton")
cache_factory.register("none", lambda **kwargs: MemoryCache(**kwargs), scope="singleton")
cache_factory.register("noop", lambda **kwargs: MemoryCache(**kwargs), scope="singleton")

from graphrag_input.input_reader_factory import InputReaderFactory
from graphrag_input.text import TextFileReader
input_factory = InputReaderFactory()
input_factory.register("text", lambda **kwargs: TextFileReader(**kwargs), scope="transient")
input_factory.register("csv", lambda **kwargs: TextFileReader(**kwargs), scope="transient")
input_factory.register("file", lambda **kwargs: TextFileReader(**kwargs), scope="transient")

from graphrag_storage.storage_factory import StorageFactory
from graphrag_storage.file_storage import FileStorage
storage_factory = StorageFactory()
storage_factory.register("file", lambda **kwargs: FileStorage(**kwargs), scope="singleton")
storage_factory.register("memory", lambda **kwargs: FileStorage(**kwargs), scope="singleton")

from graphrag_llm.completion.completion_factory import CompletionFactory
from graphrag_llm.completion.lite_llm_completion import LiteLLMCompletion
completion_factory = CompletionFactory()
completion_factory.register("openai_chat", lambda **kwargs: LiteLLMCompletion(**kwargs), scope="singleton")
completion_factory.register("openai", lambda **kwargs: LiteLLMCompletion(**kwargs), scope="singleton")
completion_factory.register("chat", lambda **kwargs: LiteLLMCompletion(**kwargs), scope="singleton")
completion_factory.register("azure_openai_chat", lambda **kwargs: LiteLLMCompletion(**kwargs), scope="singleton")

from graphrag_llm.embedding.embedding_factory import EmbeddingFactory
from graphrag_llm.embedding.lite_llm_embedding import LiteLLMEmbedding
embedding_factory = EmbeddingFactory()
embedding_factory.register("openai_embedding", lambda **kwargs: LiteLLMEmbedding(**kwargs), scope="singleton")
embedding_factory.register("openai", lambda **kwargs: LiteLLMEmbedding(**kwargs), scope="singleton")

print(f"✓ 插件注册完成", file=sys.stderr)

# 导入并运行 GraphRAG CLI
from graphrag.cli.main import app

if __name__ == "__main__":
    # 移除脚本名，保留 CLI 参数
    sys.argv[0] = "graphrag"
    app()
