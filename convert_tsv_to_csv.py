import csv
import os
import sys
import argparse

# 设置控制台编码为UTF-8，解决中文显示问题
if sys.platform.startswith('win'):
    import os
    # 使用更简单的方式设置 Windows 控制台编码
    try:
        # 设置控制台代码页为 UTF-8
        os.system('chcp 65001 > nul')
    except Exception:
        pass
    
    # 或者使用环境变量方式
    os.environ['PYTHONIOENCODING'] = 'utf-8'

def convert_tsv_to_csv(tsv_file, csv_file):
    """
    将TSV文件转换为标准CSV文件，只提取有效的三列：Title、URL、Status
    """
    try:
        # 检查TSV文件是否存在
        if not os.path.exists(tsv_file):
            print(f"错误: 找不到文件 {tsv_file}")
            return False
        
        # 读取TSV文件并写入CSV文件
        with open(tsv_file, 'r', encoding='utf-8') as tsv_input:
            with open(csv_file, 'w', newline='', encoding='utf-8-sig') as csv_output:
                # 创建TSV读取器和CSV写入器
                tsv_reader = csv.reader(tsv_input, delimiter='\t')
                csv_writer = csv.writer(csv_output, quoting=csv.QUOTE_MINIMAL)
                
                row_count = 0
                
                # 逐行转换，只提取Title、URL、Status三列
                for row in tsv_reader:
                    if row_count == 0:  # 处理标题行
                        # 写入新的标题行
                        csv_writer.writerow(['Title', 'URL', 'Status'])
                        print("提取的列名:")
                        print("  1. Title")
                        print("  2. URL") 
                        print("  3. Status")
                        print(f"原始标题行有 {len(row)} 列")
                    else:
                        # 提取第0列(Title)、第1列(URL)、第3列(Status)
                        if len(row) >= 4:
                            title = row[0].strip()
                            url = row[1].strip()
                            status = row[3].strip()
                            csv_writer.writerow([title, url, status])
                    
                    row_count += 1
        
        print(f"成功将 {tsv_file} 转换为 {csv_file}")
        print(f"数据行数: {row_count}")
        print(f"提取列数: 3 (Title, URL, Status)")
        return True
            
    except Exception as e:
        print(f"转换失败: {e}")
        return False

def main():
    """主函数"""
    parser = argparse.ArgumentParser(description='TSV转CSV转换工具')
    parser.add_argument('tsv_file', help='输入TSV文件路径')
    parser.add_argument('csv_file', help='输出CSV文件路径')
    
    # 如果没有参数，使用默认值（向后兼容）
    if len(sys.argv) == 1:
        tsv_file = "Sogrey's 人工智能面经库 - Backlog.tsv"
        csv_file = "AI_QA_issues_backlog.csv"
    else:
        args = parser.parse_args()
        tsv_file = args.tsv_file
        csv_file = args.csv_file
    
    convert_tsv_to_csv(tsv_file, csv_file)

if __name__ == "__main__":
    main()