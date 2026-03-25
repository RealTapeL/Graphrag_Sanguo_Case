#!/usr/bin/env python3
"""
知识图谱格式化表格生成器
从 extracted_entities.json 生成符合规范的实体表和关系表

输出格式：
- 实体表: id, human_readable_id, title, type, description, text_unit_ids
- 关系表: id, human_readable_id, source, target, description, text_unit_ids
"""

import json
import csv
import hashlib
from pathlib import Path
from collections import Counter


def generate_entity_id(name: str) -> str:
    """为实体生成全局唯一ID (SHA256前12位)"""
    return hashlib.sha256(name.encode('utf-8')).hexdigest()[:12]


def generate_relationship_id(source: str, target: str) -> str:
    """为关系生成全局唯一ID"""
    return hashlib.sha256(f"{source}-{target}".encode('utf-8')).hexdigest()[:12]


def format_entities(entities: list) -> list:
    """格式化实体列表为表格格式"""
    formatted = []
    for idx, entity in enumerate(entities):
        formatted.append({
            'id': generate_entity_id(entity['name']),
            'human_readable_id': idx,
            'title': entity['name'],
            'type': entity['type'],
            'description': entity['description'],
            'text_unit_ids': json.dumps(entity.get('text_unit_ids', []))
        })
    return formatted


def format_relationships(relationships: list) -> list:
    """格式化关系列表为表格格式"""
    formatted = []
    for idx, rel in enumerate(relationships):
        formatted.append({
            'id': generate_relationship_id(rel['source'], rel['target']),
            'human_readable_id': idx,
            'source': rel['source'],
            'target': rel['target'],
            'description': rel['description'],
            'text_unit_ids': json.dumps(rel.get('text_unit_ids', []))
        })
    return formatted


def save_to_csv(data: list, filepath: Path, fieldnames: list):
    """保存数据到CSV文件"""
    with open(filepath, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(data)


def print_table_preview(data: list, title: str, max_rows: int = 5):
    """打印表格预览"""
    print(f"\n{'='*70}")
    print(f"📋 {title} (前{min(max_rows, len(data))}条)")
    print(f"{'='*70}")
    
    if not data:
        print("(无数据)")
        return
    
    # 获取所有字段
    headers = list(data[0].keys())
    
    # 计算每列宽度
    col_widths = {}
    for header in headers:
        header_len = len(str(header))
        max_data_len = max(len(str(row.get(header, ''))) for row in data[:max_rows])
        col_widths[header] = min(max(header_len, max_data_len) + 2, 40)  # 最大40字符
    
    # 打印表头
    header_line = " | ".join(str(h).ljust(col_widths[h]) for h in headers)
    print(header_line)
    print("-" * len(header_line))
    
    # 打印数据行
    for row in data[:max_rows]:
        row_str = " | ".join(
            str(row.get(h, ''))[:38].ljust(col_widths[h]) for h in headers
        )
        print(row_str)
    
    if len(data) > max_rows:
        print(f"... 共 {len(data)} 条记录")


def main():
    """主函数"""
    print("="*70)
    print("🌟 知识图谱格式化表格生成器")
    print("="*70)
    
    # 检查输入文件
    input_file = Path('output/extracted_entities.json')
    if not input_file.exists():
        print(f"❌ 错误: 找不到输入文件 {input_file}")
        print("请先运行 extract_entities.py 生成实体数据")
        return 1
    
    # 读取JSON数据
    print(f"\n📖 读取数据: {input_file}")
    with open(input_file, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    entities = data.get('entities', [])
    relationships = data.get('relationships', [])
    
    print(f"   ✓ 读取到 {len(entities)} 个实体")
    print(f"   ✓ 读取到 {len(relationships)} 个关系")
    
    # 格式化数据
    print("\n🔧 格式化数据...")
    formatted_entities = format_entities(entities)
    formatted_relationships = format_relationships(relationships)
    
    # 确保输出目录存在
    output_dir = Path('output')
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # 保存实体表
    entity_file = output_dir / 'entities_formatted.csv'
    save_to_csv(
        formatted_entities,
        entity_file,
        ['id', 'human_readable_id', 'title', 'type', 'description', 'text_unit_ids']
    )
    print(f"   ✓ 实体表已保存: {entity_file}")
    
    # 保存关系表
    rel_file = output_dir / 'relationships_formatted.csv'
    save_to_csv(
        formatted_relationships,
        rel_file,
        ['id', 'human_readable_id', 'source', 'target', 'description', 'text_unit_ids']
    )
    print(f"   ✓ 关系表已保存: {rel_file}")
    
    # 打印预览
    print_table_preview(formatted_entities, "实体表")
    print_table_preview(formatted_relationships, "关系表")
    
    # 打印统计信息
    print(f"\n{'='*70}")
    print("📊 统计信息")
    print(f"{'='*70}")
    
    # 实体类型分布
    type_counter = Counter(e['type'] for e in formatted_entities)
    print(f"\n实体类型分布 (共 {len(formatted_entities)} 个):")
    for entity_type, count in type_counter.most_common():
        print(f"   • {entity_type:15s}: {count:3d} 个")
    
    print(f"\n关系总数: {len(formatted_relationships)} 个")
    
    print(f"\n{'='*70}")
    print("✅ 生成完成!")
    print(f"{'='*70}")
    print(f"\n输出文件:")
    print(f"   📄 {entity_file}")
    print(f"   📄 {rel_file}")
    
    return 0


if __name__ == '__main__':
    exit(main())
