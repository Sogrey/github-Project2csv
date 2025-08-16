import csv
import requests
from bs4 import BeautifulSoup
import time
import random
import re
import os
import sys
import argparse
from urllib.parse import urlparse

def print_progress_bar(current, total, prefix='进度', suffix='完成', length=50):
    """
    打印进度条
    """
    percent = ("{0:.1f}").format(100 * (current / float(total)))
    filled_length = int(length * current // total)
    bar = '█' * filled_length + '-' * (length - filled_length)
    print(f'\r{prefix} |{bar}| {percent}% {suffix} ({current}/{total})', end='', flush=True)
    if current == total:
        print()  # 完成时换行

class TSVToCsvConverter:
    """
    TSV到CSV转换器
    """
    @staticmethod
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
                    csv_writer = csv.writer(csv_output)
                    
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
                        else:
                            # 提取第0列(Title)、第1列(URL)、第3列(Status)
                            if len(row) >= 4:
                                extracted_row = [row[0], row[1], row[3]]
                                csv_writer.writerow(extracted_row)
                        
                        row_count += 1
            
            print(f"成功将 {tsv_file} 转换为 {csv_file}")
            print(f"数据行数: {row_count}")
            print(f"提取列数: 3 (Title, URL, Status)")
            return True
                
        except Exception as e:
            print(f"转换失败: {e}")
            return False

class GitHubIssuesCrawler:
    def __init__(self, input_csv, output_csv, delay_range=(2, 5)):
        self.input_csv = input_csv
        self.output_csv = output_csv
        self.min_delay, self.max_delay = delay_range
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        })
    
    def extract_issue_info(self, url):
        """
        从GitHub Issues URL中提取issueNumber和labels
        """
        try:
            print(f"  🔍 正在访问GitHub...")
            
            # 发送请求
            response = self.session.get(url, timeout=10)
            response.raise_for_status()
            
            # 解析HTML
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # 提取issue number
            issue_number = ""
            # 方法1: 从URL中提取
            url_match = re.search(r'/issues/(\d+)', url)
            if url_match:
                issue_number = f"#{url_match.group(1)}"
            
            # 方法2: 从页面标题中提取（备用）
            if not issue_number:
                title_element = soup.find('h1', class_='gh-header-title')
                if title_element:
                    title_text = title_element.get_text()
                    title_match = re.search(r'#(\d+)', title_text)
                    if title_match:
                        issue_number = f"#{title_match.group(1)}"
            
            # 提取labels - 使用更全面的选择器
            labels = []
            
            # 方法1: 查找新版GitHub的labels容器
            labels_container = soup.find('div', {'data-testid': 'issue-labels'})
            if labels_container:
                label_elements = labels_container.find_all(['a', 'span'], class_=re.compile(r'Label'))
                for label_elem in label_elements:
                    label_text = label_elem.get_text(strip=True)
                    if label_text and label_text not in labels:
                        labels.append(label_text)
            
            # 方法2: 查找旧版GitHub的labels容器
            if not labels:
                labels_container = soup.find('div', class_='js-issue-labels')
                if labels_container:
                    label_elements = labels_container.find_all(['a', 'span'])
                    for label_elem in label_elements:
                        label_text = label_elem.get_text(strip=True)
                        if label_text and label_text not in labels:
                            labels.append(label_text)
            
            # 方法3: 查找所有包含labels路径的链接
            if not labels:
                label_links = soup.find_all('a', href=re.compile(r'/labels/[^/]+$'))
                for link in label_links:
                    label_text = link.get_text(strip=True)
                    if label_text and len(label_text) < 50 and label_text not in labels:  # 过滤掉过长的文本
                        labels.append(label_text)
            
            # 方法4: 查找侧边栏的labels
            if not labels:
                sidebar = soup.find('div', class_='BorderGrid-cell')
                if sidebar:
                    label_elements = sidebar.find_all('a', href=re.compile(r'/labels/'))
                    for label_elem in label_elements:
                        label_text = label_elem.get_text(strip=True)
                        if label_text and len(label_text) < 50 and label_text not in labels:
                            labels.append(label_text)
            
            print(f"  📝 Issue: {issue_number}, Labels: {len(labels)} 个")
            
            return issue_number, labels
            
        except requests.RequestException as e:
            error_msg = str(e) if e else "未知错误"
            print(f"  ❌ 请求失败: {error_msg}")
            if error_msg and ("404" in error_msg or "Not Found" in error_msg):
                print(f"  ℹ️  Issue可能已被删除或私有")
            return "", []
        except Exception as e:
            print(f"  ❌ 解析失败: {str(e)}")
            return "", []
    
    def process_csv(self):
        """
        处理CSV文件，爬取每个URL的详细信息（边读边写模式）
        """
        if not os.path.exists(self.input_csv):
            print(f"错误: 输入文件 {self.input_csv} 不存在")
            return
        
        try:
            # 先统计总行数
            with open(self.input_csv, 'r', encoding='utf-8-sig') as file:
                reader = csv.DictReader(file)
                total_rows = sum(1 for row in reader)
            
            # 边读边写处理
            with open(self.input_csv, 'r', encoding='utf-8-sig') as input_file:
                with open(self.output_csv, 'w', newline='', encoding='utf-8-sig') as output_file:
                    reader = csv.DictReader(input_file)
                    
                    # 验证必要的列是否存在
                    required_columns = ['Title', 'URL', 'Status']
                    if reader.fieldnames is None or not all(col in reader.fieldnames for col in required_columns):
                        print(f"错误: CSV文件缺少必要的列: {required_columns}")
                        return
                    
                    # 设置输出文件的字段名
                    fieldnames = ['Title', 'issueNumber', 'URL', 'labels', 'Status']
                    writer = csv.DictWriter(output_file, fieldnames=fieldnames)
                    writer.writeheader()
                    
                    current_row = 0
                    processed_count = 0
                    
                    for row in reader:
                        current_row += 1
                        title = row['Title'].strip()
                        url = row['URL'].strip()
                        status = row['Status'].strip()
                        
                        # 显示进度条
                        print_progress_bar(current_row, total_rows, '处理进度', '完成')
                        print(f"\n[{current_row}/{total_rows}] 处理: {title[:50]}...")
                        
                        # 验证URL格式
                        if not url.startswith('https://github.com/'):
                            print(f"  ⚠️  跳过无效URL")
                            # 直接写入无效URL的记录
                            writer.writerow({
                                'Title': title,
                                'issueNumber': '',
                                'URL': url,
                                'labels': '',
                                'Status': status
                            })
                            processed_count += 1
                            
                            # 强制刷新输出缓冲区，确保数据立即写入磁盘
                            output_file.flush()
                            os.fsync(output_file.fileno())  # 强制同步到磁盘
                            
                            print(f"  ✅ 已保存 (无效URL)")
                            print(f"  💾 数据已写入磁盘")
                            continue
                        
                        # 爬取issue详细信息
                        issue_number, labels = self.extract_issue_info(url)
                        
                        # 将labels列表转换为字符串
                        labels_str = '|'.join(labels) if labels else ''
                        
                        # 立即写入处理后的数据
                        writer.writerow({
                            'Title': title,
                            'issueNumber': issue_number,
                            'URL': url,
                            'labels': labels_str,
                            'Status': status
                        })
                        processed_count += 1
                        
                        # 强制刷新输出缓冲区，确保数据立即写入磁盘
                        output_file.flush()
                        os.fsync(output_file.fileno())  # 强制同步到磁盘
                        
                        # 显示处理完成标记
                        labels_info = f"({len(labels)} labels)" if labels else "(no labels)"
                        print(f"  ✅ 已保存 {issue_number} {labels_info}")
                        print(f"  💾 数据已写入磁盘")
                        
                        # 随机延时
                        if current_row < total_rows:  # 最后一行不需要延时
                            delay = random.uniform(self.min_delay, self.max_delay)
                            print(f"  等待 {delay:.1f} 秒...")
                            time.sleep(delay)
            
            # 显示最终进度条
            print_progress_bar(total_rows, total_rows, '处理进度', '完成')
            print(f"\n\n🎉 处理完成!")
            print(f"✅ 成功保存增强后的CSV文件: {self.output_csv}")
            print(f"📊 总共处理了 {processed_count} 条记录")
            
            # 统计信息
            self.print_statistics()
        
        except Exception as e:
            print(f"处理CSV文件失败: {e}")
            return
    
    def print_statistics(self):
        """
        打印处理统计信息
        """
        try:
            with open(self.output_csv, 'r', encoding='utf-8-sig') as file:
                reader = csv.DictReader(file)
                rows = list(reader)
                
                total_count = len(rows)
                with_labels = sum(1 for row in rows if row.get('labels', '').strip())
                with_issue_number = sum(1 for row in rows if row.get('issueNumber', '').strip())
                
                print(f"成功提取issue number的记录: {with_issue_number}/{total_count}")
                print(f"成功提取labels的记录: {with_labels}/{total_count}")
                
        except Exception as e:
            print(f"统计信息生成失败: {e}")

def parse_arguments():
    """
    解析命令行参数
    """
    parser = argparse.ArgumentParser(
        description='GitHub Issues 数据增强爬虫',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
使用示例:
  python enhanced_issues_crawler.py input.tsv                    # 处理TSV文件
  python enhanced_issues_crawler.py input.csv                    # 处理CSV文件
  python enhanced_issues_crawler.py input.tsv -o output.csv      # 指定输出文件
  python enhanced_issues_crawler.py input.csv --delay 3 6        # 设置延时范围
        """
    )
    
    parser.add_argument(
        'input_file',
        help='输入文件路径 (支持 .tsv 或 .csv 格式)'
    )
    
    parser.add_argument(
        '-o', '--output',
        help='输出CSV文件路径 (默认: AI_QA_issues_enhanced.csv)',
        default='AI_QA_issues_enhanced.csv'
    )
    
    parser.add_argument(
        '--delay',
        nargs=2,
        type=float,
        metavar=('MIN', 'MAX'),
        help='请求延时范围(秒) (默认: 2 5)',
        default=[2.0, 5.0]
    )
    
    parser.add_argument(
        '--temp-csv',
        help='临时CSV文件路径 (当输入为TSV时使用, 默认: temp_converted.csv)',
        default='temp_converted.csv'
    )
    
    return parser.parse_args()

def main():
    """
    主函数
    """
    print("GitHub Issues 数据增强爬虫")
    print("=" * 60)
    
    # 解析命令行参数
    args = parse_arguments()
    
    input_file = args.input_file
    output_file = args.output
    delay_range = tuple(args.delay)
    temp_csv = args.temp_csv
    
    # 检查输入文件是否存在
    if not os.path.exists(input_file):
        print(f"错误: 输入文件 {input_file} 不存在")
        return 1
    
    # 确定文件类型
    file_ext = os.path.splitext(input_file)[1].lower()
    
    if file_ext == '.tsv':
        print(f"检测到TSV文件: {input_file}")
        print(f"正在转换为CSV格式...")
        print("-" * 40)
        
        # 转换TSV到CSV
        converter = TSVToCsvConverter()
        if not converter.convert_tsv_to_csv(input_file, temp_csv):
            print("TSV转换失败")
            return 1
        
        # 使用转换后的CSV文件作为输入
        csv_input = temp_csv
        print(f"TSV转换完成，临时文件: {csv_input}")
        
    elif file_ext == '.csv':
        print(f"检测到CSV文件: {input_file}")
        csv_input = input_file
        
    else:
        print(f"错误: 不支持的文件格式 {file_ext}")
        print("支持的格式: .tsv, .csv")
        return 1
    
    print("\n" + "=" * 60)
    print("开始数据增强处理...")
    print(f"输入文件: {csv_input}")
    print(f"输出文件: {output_file}")
    print(f"请求延时: {delay_range[0]}-{delay_range[1]}秒")
    print("-" * 60)
    
    # 创建爬虫实例并处理
    crawler = GitHubIssuesCrawler(
        input_csv=csv_input,
        output_csv=output_file,
        delay_range=delay_range
    )
    
    crawler.process_csv()
    
    # 清理临时文件
    if file_ext == '.tsv' and os.path.exists(temp_csv):
        try:
            os.remove(temp_csv)
            print(f"已清理临时文件: {temp_csv}")
        except Exception as e:
            print(f"清理临时文件失败: {e}")
    
    print("\n处理完成!")
    return 0

if __name__ == "__main__":
    sys.exit(main())