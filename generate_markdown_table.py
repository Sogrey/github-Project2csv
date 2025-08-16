#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
根据Status分类生成Markdown表格脚本
读取CSV文件，按Status分类，生成格式化的Markdown表格
"""

import csv
import sys
import argparse
from collections import defaultdict

def read_csv_and_classify(csv_file):
    """
    读取CSV文件并按Status分类
    """
    categories = defaultdict(list)
    
    try:
        with open(csv_file, 'r', encoding='utf-8-sig') as file:
            reader = csv.DictReader(file)
            
            # 验证必要的列是否存在
            required_columns = ['Title', 'issueNumber', 'URL', 'Status']
            if reader.fieldnames is None:
                print("错误: CSV文件没有列名或文件为空")
                return None
            if not all(col in reader.fieldnames for col in required_columns):
                print(f"错误: CSV文件缺少必要的列: {required_columns}")
                print(f"实际列名: {reader.fieldnames}")
                return None
            
            for row in reader:
                title = row['Title'].strip()
                issue_number = row['issueNumber'].strip()
                url = row['URL'].strip()
                status = row['Status'].strip()
                
                # 跳过空的记录
                if not title or not issue_number or not url or not status:
                    continue
                
                # 按Status分类
                categories[status].append({
                    'title': title,
                    'issue_number': issue_number,
                    'url': url
                })
        
        return categories
    
    except FileNotFoundError:
        print(f"错误: 找不到文件 {csv_file}")
        return None
    except Exception as e:
        print(f"读取文件失败: {e}")
        return None

def generate_markdown_table(categories, output_file=None):
    """
    生成Markdown表格
    """
    if not categories:
        print("没有数据可以生成表格")
        return
    
    # 生成Markdown表格
    markdown_lines = []
    markdown_lines.append("| 分类       | issues                                                       | 备注 |")
    markdown_lines.append("| ---------- | ------------------------------------------------------------ | ---- |")
    
    # 按分类名排序
    for category in sorted(categories.keys()):
        issues = categories[category]
        
        # 生成该分类下的所有issues
        issue_links = []
        for issue in issues:
            issue_link = f"[{issue['issue_number']}]({issue['url']}) {issue['title']}"
            issue_links.append(issue_link)
        
        # 用<br/>连接所有issues，最后一个不加<br/>
        issues_text = "<br/>".join(issue_links)
        
        # 添加表格行
        markdown_lines.append(f"| {category} | {issues_text} |      |")
    
    # 输出结果
    markdown_content = "\n".join(markdown_lines)
    
    if output_file:
        try:
            with open(output_file, 'w', encoding='utf-8') as f:
                f.write(markdown_content)
            print(f"✅ Markdown表格已保存到: {output_file}")
        except Exception as e:
            print(f"保存文件失败: {e}")
    else:
        print("\n生成的Markdown表格:")
        print("=" * 80)
        print(markdown_content)
        print("=" * 80)
    
    return markdown_content

def print_statistics(categories):
    """
    打印统计信息
    """
    total_issues = sum(len(issues) for issues in categories.values())
    print(f"\n📊 统计信息:")
    print(f"总分类数: {len(categories)}")
    print(f"总issues数: {total_issues}")
    print("\n各分类详情:")
    for category in sorted(categories.keys()):
        print(f"  - {category}: {len(categories[category])} 个issues")

def parse_arguments():
    """
    解析命令行参数
    """
    parser = argparse.ArgumentParser(
        description='根据Status分类生成Markdown表格',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
使用示例:
  python generate_markdown_table.py input.csv                    # 输出到控制台
  python generate_markdown_table.py input.csv -o output.md       # 保存到文件
  python generate_markdown_table.py input.csv --stats            # 显示统计信息
        """
    )
    
    parser.add_argument(
        'input_file',
        help='输入CSV文件路径'
    )
    
    parser.add_argument(
        '-o', '--output',
        help='输出Markdown文件路径 (可选，不指定则输出到控制台)',
        default=None
    )
    
    parser.add_argument(
        '--stats',
        action='store_true',
        help='显示统计信息'
    )
    
    return parser.parse_args()

def main():
    """
    主函数
    """
    print("根据Status分类生成Markdown表格")
    print("=" * 60)
    
    # 解析命令行参数
    args = parse_arguments()
    
    # 读取CSV文件并分类
    print(f"正在读取文件: {args.input_file}")
    categories = read_csv_and_classify(args.input_file)
    
    if categories is None:
        return 1
    
    if not categories:
        print("没有找到有效的数据")
        return 1
    
    # 显示统计信息
    if args.stats:
        print_statistics(categories)
    
    # 生成Markdown表格
    generate_markdown_table(categories, args.output)
    
    print("\n✅ 处理完成!")
    return 0

if __name__ == "__main__":
    sys.exit(main())