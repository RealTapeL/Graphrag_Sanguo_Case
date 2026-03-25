#!/usr/bin/env python3
"""
实体抽取脚本 - 支持大文件分块处理
使用 DeepSeek API 从文本中抽取实体和关系
"""

import os
import json
import asyncio
from pathlib import Path
from datetime import datetime
from collections import OrderedDict

# 加载环境变量
env_path = Path('.env')
if env_path.exists():
    with open(env_path, 'r') as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith('#') and '=' in line:
                key, value = line.split('=', 1)
                os.environ.setdefault(key, value)

# 检查 API Key
if os.getenv('GRAPHRAG_API_KEY', '').startswith('your_'):
    print("❌ 错误: 请编辑 .env 文件，填入实际的 DeepSeek API Key")
    exit(1)


# 实体抽取提示词
ENTITY_EXTRACTION_PROMPT = '''
-Goal-
从给定的文本中抽取所有实体（人物、地点、组织、事件）以及它们之间的关系。

-实体类型-
PERSON: 人物（如刘备、曹操、关羽等）
GEO: 地点（如荆州、赤壁、许昌等）
ORGANIZATION: 组织/势力（如蜀汉、曹魏、东吴等）
EVENT: 事件（如赤壁之战、桃园结义等）
TITLE: 称号/职位（如丞相、大将军等）

-输出格式-
1. 实体列表，每行一个：
   ENTITY|<实体名称>|<实体类型>|<实体描述>

2. 关系列表，每行一个：
   RELATIONSHIP|<源实体>|<目标实体>|<关系描述>|<关系强度(1-10)>

3. 最后输出：COMPLETE

-示例-
文本：刘备和关羽在桃园结义，发誓同生共死。

输出：
ENTITY|刘备|PERSON|蜀汉开国皇帝，与关羽张飞结为兄弟
ENTITY|关羽|PERSON|刘备的结义兄弟，武圣
ENTITY|桃园|GEO|刘备关羽张飞结义的地点
RELATIONSHIP|刘备|关羽|结义兄弟，誓同生死|10
COMPLETE

-真实数据-
文本：
{text}

输出：
'''


async def extract_entities_from_chunk(text: str, client, chunk_idx: int = 0, total_chunks: int = 1):
    """从单块文本中抽取实体"""
    try:
        prompt = ENTITY_EXTRACTION_PROMPT.format(text=text[:4000])  # 每块限制4000字符
        
        if total_chunks > 1:
            print(f"🤖 正在处理第 {chunk_idx + 1}/{total_chunks} 块文本...")
        else:
            print(f"🤖 正在调用 DeepSeek API 抽取实体...")
        
        start_time = datetime.now()
        
        response = await client.chat.completions.create(
            model=os.getenv('GRAPHRAG_LLM_MODEL', 'deepseek-chat'),
            messages=[
                {"role": "system", "content": "你是一个专业的实体抽取助手。请严格按照输出格式返回结果。"},
                {"role": "user", "content": prompt}
            ],
            temperature=0.3,
            max_tokens=2000
        )
        
        duration = (datetime.now() - start_time).total_seconds()
        
        result = response.choices[0].message.content
        data = parse_extraction_result(result, chunk_idx)
        
        print(f"✓ 块 {chunk_idx + 1} 完成，耗时 {duration:.2f} 秒，提取 {len(data['entities'])} 个实体")
        return data
        
    except Exception as e:
        print(f"❌ 块 {chunk_idx + 1} 错误: {e}")
        return {'entities': [], 'relationships': []}


async def extract_entities_from_text(text: str, api_key: str = None):
    """从文本中抽取实体（支持大文件分块处理）"""
    from openai import AsyncOpenAI
    
    client = AsyncOpenAI(
        api_key=api_key or os.getenv('GRAPHRAG_API_KEY'),
        base_url=os.getenv('GRAPHRAG_API_BASE', 'https://api.deepseek.com')
    )
    
    # 分块大小（字符数）
    CHUNK_SIZE = 4000
    OVERLAP = 500  # 重叠区域，避免实体被截断
    
    # 如果文本较短，直接处理
    if len(text) <= CHUNK_SIZE:
        return await extract_entities_from_chunk(text, client)
    
    # 大文件分块处理
    print(f"📄 文本较长 ({len(text):,} 字符)，将分块处理...")
    
    chunks = []
    start = 0
    while start < len(text):
        end = min(start + CHUNK_SIZE, len(text))
        # 尝试在句号或段落处分割
        if end < len(text):
            # 寻找最近的句号或换行
            for sep in ['。\n', '。', '\n\n', '\n', ' ']:
                pos = text.rfind(sep, start + CHUNK_SIZE - 1000, end)
                if pos > start:
                    end = pos + len(sep)
                    break
        
        chunks.append(text[start:end])
        start = end - OVERLAP if end < len(text) else end
    
    print(f"📦 共分为 {len(chunks)} 块进行处理")
    
    # 顺序处理每块（避免API限流）
    all_entities = []
    all_relationships = []
    
    for i, chunk in enumerate(chunks):
        data = await extract_entities_from_chunk(chunk, client, i, len(chunks))
        all_entities.extend(data['entities'])
        all_relationships.extend(data['relationships'])
        
        # 添加小延迟避免限流
        if i < len(chunks) - 1:
            await asyncio.sleep(0.5)
    
    # 去重
    unique_entities = deduplicate_entities(all_entities)
    unique_relationships = deduplicate_relationships(all_relationships)
    
    print(f"\n📊 合并去重后: {len(unique_entities)} 个实体, {len(unique_relationships)} 个关系")
    
    return {
        'entities': unique_entities,
        'relationships': unique_relationships
    }


def deduplicate_entities(entities: list) -> list:
    """实体去重（按名称），合并text_unit_ids"""
    seen = OrderedDict()
    for e in entities:
        key = e['name'].strip()
        if key and key not in seen:
            seen[key] = e
        else:
            # 合并text_unit_ids
            if key in seen:
                existing_ids = set(seen[key].get('text_unit_ids', []))
                new_ids = set(e.get('text_unit_ids', []))
                seen[key]['text_unit_ids'] = list(existing_ids | new_ids)
    return list(seen.values())


def deduplicate_relationships(relationships: list) -> list:
    """关系去重（按源-目标对），合并text_unit_ids"""
    seen = OrderedDict()
    for r in relationships:
        key = (r['source'].strip(), r['target'].strip())
        if key not in seen:
            seen[key] = r
        else:
            # 合并text_unit_ids
            existing_ids = set(seen[key].get('text_unit_ids', []))
            new_ids = set(r.get('text_unit_ids', []))
            seen[key]['text_unit_ids'] = list(existing_ids | new_ids)
    return list(seen.values())


def parse_extraction_result(result_text: str, chunk_idx: int = 0):
    """解析抽取结果"""
    entities = []
    relationships = []
    text_unit_id = f"chunk_{chunk_idx}"  # 文本单元ID
    
    for line in result_text.strip().split('\n'):
        line = line.strip()
        if not line or line == 'COMPLETE':
            continue
            
        parts = line.split('|')
        if len(parts) < 2:
            continue
            
        record_type = parts[0].upper()
        
        if record_type == 'ENTITY' and len(parts) >= 4:
            entities.append({
                'name': parts[1].strip(),
                'type': parts[2].strip(),
                'description': parts[3].strip(),
                'text_unit_ids': [text_unit_id]  # 添加来源文本单元ID
            })
        elif record_type == 'RELATIONSHIP' and len(parts) >= 5:
            relationships.append({
                'source': parts[1].strip(),
                'target': parts[2].strip(),
                'description': parts[3].strip(),
                'weight': int(parts[4].strip()) if parts[4].strip().isdigit() else 5,
                'text_unit_ids': [text_unit_id]  # 添加来源文本单元ID
            })
    
    return {'entities': entities, 'relationships': relationships}


def print_results(data: dict):
    """打印抽取结果"""
    if not data:
        print("❌ 没有抽取到任何数据")
        return
    
    entities = data.get('entities', [])
    relationships = data.get('relationships', [])
    
    print("\n" + "=" * 60)
    print(f"📊 抽取结果统计")
    print("=" * 60)
    print(f"实体数量: {len(entities)}")
    print(f"关系数量: {len(relationships)}")
    
    if entities:
        print("\n" + "-" * 60)
        print("👤 实体列表 (前20个)")
        print("-" * 60)
        for i, e in enumerate(entities[:20], 1):
            print(f"{i}. [{e['type']}] {e['name']}")
            desc = e['description'][:50] + "..." if len(e['description']) > 50 else e['description']
            print(f"   {desc}")
        if len(entities) > 20:
            print(f"... 还有 {len(entities) - 20} 个实体")
    
    if relationships:
        print("\n" + "-" * 60)
        print("🔗 关系列表 (前20个)")
        print("-" * 60)
        for i, r in enumerate(relationships[:20], 1):
            print(f"{i}. {r['source']} → {r['target']}: {r['description']}")
        if len(relationships) > 20:
            print(f"... 还有 {len(relationships) - 20} 个关系")
    
    print("\n" + "=" * 60)


def save_results(data: dict, output_file: str = 'output/extracted_entities.json'):
    """保存结果到文件"""
    Path(output_file).parent.mkdir(parents=True, exist_ok=True)
    
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    
    print(f"✓ 结果已保存到: {output_file}")


async def main():
    """主函数"""
    import sys
    
    # 获取输入文本
    if len(sys.argv) > 1:
        # 从命令行参数读取文件
        input_file = sys.argv[1]
        with open(input_file, 'r', encoding='utf-8') as f:
            text = f.read()
        print(f"✓ 已加载文件: {input_file}")
    else:
        # 默认读取 input/three_kingdoms.txt
        input_file = 'input/three_kingdoms.txt'
        if Path(input_file).exists():
            with open(input_file, 'r', encoding='utf-8') as f:
                text = f.read()
            print(f"✓ 已加载文件: {input_file}")
        else:
            # 使用示例文本
            text = """刘备，字玄德，是东汉末年蜀汉的开国皇帝。
他与关羽、张飞在桃园结义，誓同生死。
诸葛亮是刘备的丞相，为蜀汉鞠躬尽瘁。"""
            print("✓ 使用示例文本")
    
    print(f"📝 文本长度: {len(text):,} 字符")
    print("-" * 60)
    
    # 抽取实体
    result = await extract_entities_from_text(text)
    
    if result:
        print_results(result)
        save_results(result)
    else:
        print("❌ 实体抽取失败")


if __name__ == '__main__':
    asyncio.run(main())
