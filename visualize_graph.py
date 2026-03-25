#!/usr/bin/env python3
"""
三国演义知识图谱可视化脚本
支持导出 GraphML 和生成统计报告
"""

import os
import sys
import pandas as pd
import logging
from pathlib import Path
from collections import Counter

try:
    import matplotlib.pyplot as plt
    import matplotlib
    matplotlib.use('Agg')  # 无GUI环境
    HAS_MATPLOTLIB = True
except ImportError:
    HAS_MATPLOTLIB = False

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def load_data():
    """加载知识图谱数据"""
    output_dir = Path('output')
    
    data = {}
    files = {
        'entities': 'entities.parquet',
        'relationships': 'relationships.parquet',
        'communities': 'communities.parquet',
        'community_reports': 'community_reports.parquet',
    }
    
    for key, filename in files.items():
        filepath = output_dir / filename
        if filepath.exists():
            data[key] = pd.read_parquet(filepath)
            logger.info(f"✓ 加载 {filename}: {len(data[key])} 条记录")
        else:
            logger.warning(f"✗ 文件不存在: {filename}")
            data[key] = None
    
    return data


def generate_statistics(data):
    """生成统计报告"""
    print("\n" + "="*60)
    print("📊 知识图谱统计报告")
    print("="*60)
    
    # 实体统计
    if data.get('entities') is not None:
        entities_df = data['entities']
        print(f"\n【实体统计】")
        print(f"  总实体数: {len(entities_df)}")
        
        if 'type' in entities_df.columns:
            type_counts = entities_df['type'].value_counts()
            print(f"\n  实体类型分布:")
            for entity_type, count in type_counts.head(10).items():
                print(f"    - {entity_type}: {count}")
        
        if 'degree' in entities_df.columns:
            avg_degree = entities_df['degree'].mean()
            max_degree = entities_df['degree'].max()
            print(f"\n  连接度统计:")
            print(f"    平均连接度: {avg_degree:.2f}")
            print(f"    最大连接度: {max_degree}")
            
            # 找出中心度最高的实体
            top_entities = entities_df.nlargest(5, 'degree')
            print(f"\n  中心度最高的实体 (Top 5):")
            for _, row in top_entities.iterrows():
                print(f"    - {row.get('title', 'N/A')} (度: {row['degree']})")
    
    # 关系统计
    if data.get('relationships') is not None:
        rel_df = data['relationships']
        print(f"\n【关系统计】")
        print(f"  总关系数: {len(rel_df)}")
        
        if 'weight' in rel_df.columns:
            avg_weight = rel_df['weight'].mean()
            print(f"  平均关系权重: {avg_weight:.2f}")
    
    # 社区统计
    if data.get('communities') is not None:
        comm_df = data['communities']
        print(f"\n【社区统计】")
        print(f"  总社区数: {len(comm_df)}")
        
        if 'level' in comm_df.columns:
            level_counts = comm_df['level'].value_counts().sort_index()
            print(f"\n  社区层级分布:")
            for level, count in level_counts.items():
                print(f"    - Level {level}: {count} 个社区")
    
    # 社区报告统计
    if data.get('community_reports') is not None:
        report_df = data['community_reports']
        print(f"\n【社区报告统计】")
        print(f"  总报告数: {len(report_df)}")
        
        if 'rank' in report_df.columns:
            avg_rank = report_df['rank'].mean()
            print(f"  平均重要性评分: {avg_rank:.2f}")


def export_entity_list(data, output_file='output/entity_list.txt'):
    """导出实体列表"""
    if data.get('entities') is None:
        logger.warning("无实体数据，跳过导出")
        return
    
    entities_df = data['entities']
    
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write("三国演义知识图谱 - 实体列表\n")
        f.write("="*60 + "\n\n")
        
        for _, row in entities_df.iterrows():
            title = row.get('title', 'N/A')
            entity_type = row.get('type', 'N/A')
            description = row.get('description', '')
            degree = row.get('degree', 0)
            
            f.write(f"【{title}】\n")
            f.write(f"  类型: {entity_type}\n")
            f.write(f"  连接度: {degree}\n")
            if description:
                f.write(f"  描述: {description[:200]}...\n")
            f.write("\n")
    
    logger.info(f"✓ 实体列表已导出: {output_file}")


def export_relationship_list(data, output_file='output/relationship_list.txt'):
    """导出关系列表"""
    if data.get('relationships') is None:
        logger.warning("无关系数据，跳过导出")
        return
    
    rel_df = data['relationships']
    
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write("三国演义知识图谱 - 关系列表\n")
        f.write("="*60 + "\n\n")
        
        for _, row in rel_df.iterrows():
            source = row.get('source', 'N/A')
            target = row.get('target', 'N/A')
            description = row.get('description', '')
            weight = row.get('weight', 0)
            
            f.write(f"【{source}】→ 【{target}】\n")
            f.write(f"  权重: {weight}\n")
            if description:
                f.write(f"  描述: {description[:200]}...\n")
            f.write("\n")
    
    logger.info(f"✓ 关系列表已导出: {output_file}")


def create_visualizations(data):
    """创建可视化图表"""
    if not HAS_MATPLOTLIB:
        logger.warning("未安装 matplotlib，跳过可视化图表生成")
        logger.info("安装命令: pip install matplotlib")
        return
    
    output_dir = Path('output/visualizations')
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # 1. 实体类型分布图
    if data.get('entities') is not None and 'type' in data['entities'].columns:
        plt.figure(figsize=(10, 6))
        type_counts = data['entities']['type'].value_counts()
        type_counts.plot(kind='bar', color='skyblue')
        plt.title('Entity Type Distribution', fontsize=14)
        plt.xlabel('Entity Type')
        plt.ylabel('Count')
        plt.xticks(rotation=45, ha='right')
        plt.tight_layout()
        plt.savefig(output_dir / 'entity_type_distribution.png', dpi=150)
        plt.close()
        logger.info(f"✓ 实体类型分布图已保存")
    
    # 2. 实体连接度分布图
    if data.get('entities') is not None and 'degree' in data['entities'].columns:
        plt.figure(figsize=(10, 6))
        degrees = data['entities']['degree']
        plt.hist(degrees, bins=20, color='lightgreen', edgecolor='black')
        plt.title('Entity Degree Distribution', fontsize=14)
        plt.xlabel('Degree')
        plt.ylabel('Count')
        plt.tight_layout()
        plt.savefig(output_dir / 'entity_degree_distribution.png', dpi=150)
        plt.close()
        logger.info(f"✓ 实体连接度分布图已保存")
    
    # 3. 社区层级分布图
    if data.get('communities') is not None and 'level' in data['communities'].columns:
        plt.figure(figsize=(8, 6))
        level_counts = data['communities']['level'].value_counts().sort_index()
        level_counts.plot(kind='bar', color='coral')
        plt.title('Community Level Distribution', fontsize=14)
        plt.xlabel('Level')
        plt.ylabel('Number of Communities')
        plt.xticks(rotation=0)
        plt.tight_layout()
        plt.savefig(output_dir / 'community_level_distribution.png', dpi=150)
        plt.close()
        logger.info(f"✓ 社区层级分布图已保存")
    
    # 4. Top 10 实体（按连接度）
    if data.get('entities') is not None and 'degree' in data['entities'].columns:
        plt.figure(figsize=(12, 6))
        top_entities = data['entities'].nlargest(10, 'degree')
        plt.barh(top_entities['title'], top_entities['degree'], color='gold')
        plt.title('Top 10 Entities by Degree', fontsize=14)
        plt.xlabel('Degree')
        plt.ylabel('Entity')
        plt.gca().invert_yaxis()
        plt.tight_layout()
        plt.savefig(output_dir / 'top_entities_by_degree.png', dpi=150)
        plt.close()
        logger.info(f"✓ Top 10 实体图已保存")
    
    logger.info(f"\n✓ 所有可视化图表已保存到: {output_dir}/")


def main():
    """主函数"""
    print("="*60)
    print("🔍 GraphRAG 知识图谱可视化工具")
    print("="*60)
    
    # 加载数据
    logger.info("正在加载数据...")
    data = load_data()
    
    # 生成统计报告
    generate_statistics(data)
    
    # 导出列表
    print("\n" + "="*60)
    print("📁 导出文件")
    print("="*60)
    export_entity_list(data)
    export_relationship_list(data)
    
    # 创建可视化
    print("\n" + "="*60)
    print("📈 生成可视化图表")
    print("="*60)
    create_visualizations(data)
    
    print("\n" + "="*60)
    print("✅ 可视化完成！")
    print("="*60)
    print("\n生成的文件:")
    print("  - output/entity_list.txt")
    print("  - output/relationship_list.txt")
    print("  - output/visualizations/*.png")
    if Path('output/graph.graphml').exists():
        print("  - output/graph.graphml (可用 Gephi 打开)")


if __name__ == '__main__':
    main()
