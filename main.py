#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
GitHub Issues 数据处理完整流程
支持命令行参数的主程序
"""

import os
import sys
import subprocess
import argparse

# 设置控制台编码为UTF-8，解决中文显示问题
if sys.platform.startswith('win'):
    try:
        # 设置环境变量来确保UTF-8编码
        os.environ['PYTHONIOENCODING'] = 'utf-8'
    except:
        # 如果编码设置失败，继续执行
        pass

def run_command(command, description, show_realtime=False):
    """运行命令并显示结果"""
    print(f"\n{'='*60}")
    print(f"执行: {description}")
    print(f"命令: {command}")
    print('='*60)
    
    try:
        if show_realtime:
            # 实时显示输出，不缓冲
            process = subprocess.Popen(command, shell=True, 
                                     stdout=subprocess.PIPE, 
                                     stderr=subprocess.STDOUT,
                                     text=True, encoding='utf-8', 
                                     errors='ignore', bufsize=1, 
                                     universal_newlines=True)
            
            # 实时读取并显示输出
            if process.stdout:
                while True:
                    output = process.stdout.readline()
                    if output == '' and process.poll() is not None:
                        break
                    if output:
                        print(output.strip())
            
            # 等待进程完成
            return_code = process.poll()
            if return_code == 0:
                return True
            else:
                print(f"命令执行失败，返回码: {return_code}")
                return False
        else:
            # 原有的缓冲模式
            result = subprocess.run(command, shell=True, check=True, 
                                  capture_output=True, text=True, 
                                  encoding='utf-8', errors='ignore')
            print(result.stdout)
            if result.stderr:
                print("警告信息:")
                print(result.stderr)
            return True
    except subprocess.CalledProcessError as e:
        print(f"执行失败: {e}")
        if e.stderr:
            print(f"错误输出: {e.stderr}")
        return False
    except Exception as e:
        print(f"命令执行异常: {e}")
        return False

def check_file_exists(filename, description):
    """检查文件是否存在"""
    if os.path.exists(filename):
        print(f"✅ {description}: {filename}")
        return True
    else:
        print(f"❌ {description}: {filename} (文件不存在)")
        return False

def parse_arguments():
    """解析命令行参数"""
    parser = argparse.ArgumentParser(
        description='GitHub Issues 数据处理完整流程',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
使用示例:
  python main.py input.tsv                          # 使用默认输出文件执行完整流程
  python main.py input.tsv -o output.csv            # 指定输出文件
  python main.py input.tsv --only-clean             # 仅执行数据清洗
  python main.py input.csv --skip-clean             # 跳过数据清洗步骤
  python main.py input.tsv --delay 3 8              # 设置爬虫延时范围
        """
    )
    
    parser.add_argument(
        'input_file',
        help='输入文件路径 (必传参数，支持 .tsv 或 .csv 格式)'
    )
    
    parser.add_argument(
        '-o', '--output',
        help='最终输出文件路径 (默认: 输入文件同名+_final.csv)',
        default=None
    )
    
    parser.add_argument(
        '--delay',
        nargs=2,
        type=float,
        metavar=('MIN', 'MAX'),
        help='爬虫请求延时范围(秒) (默认: 2 5)',
        default=[2.0, 5.0]
    )
    
    parser.add_argument(
        '--skip-clean',
        action='store_true',
        help='跳过数据清洗步骤（假设CSV文件已存在）'
    )
    
    parser.add_argument(
        '--only-clean',
        action='store_true',
        help='仅执行数据清洗步骤'
    )
    
    parser.add_argument(
        '--verbose',
        action='store_true',
        help='显示详细输出信息'
    )
    
    return parser.parse_args()

def main():
    """主函数"""
    args = parse_arguments()
    
    print("GitHub Issues 数据处理完整流程")
    print("="*60)
    
    # 检查输入文件
    input_file = args.input_file
    if not os.path.exists(input_file):
        print(f"❌ 错误: 输入文件 {input_file} 不存在")
        return 1
    
    # 确定文件名和路径
    input_name = os.path.splitext(os.path.basename(input_file))[0]
    input_dir = os.path.dirname(input_file) or '.'
    
    # 设置中间CSV文件路径（同名.csv）
    temp_csv = os.path.join(input_dir, f"{input_name}.csv")
    
    # 设置输出文件路径
    if args.output:
        output_file = args.output
    else:
        output_file = os.path.join(input_dir, f"{input_name}_final.csv")
    
    # 确定文件类型和处理流程
    file_ext = os.path.splitext(input_file)[1].lower()
    
    if args.verbose:
        print(f"输入文件: {input_file}")
        print(f"中间CSV: {temp_csv}")
        print(f"输出文件: {output_file}")
        print(f"延时范围: {args.delay[0]}-{args.delay[1]}秒")
        print(f"跳过清洗: {args.skip_clean}")
        print(f"仅清洗: {args.only_clean}")
    
    # 步骤1: 数据清洗（如果需要）
    if not args.skip_clean:
        print("\n1. 执行数据清洗...")
        
        if file_ext == '.tsv':
            # TSV文件需要转换
            clean_command = f'python convert_tsv_to_csv.py "{input_file}" "{temp_csv}"'
            if not run_command(clean_command, "TSV转CSV数据清洗"):
                print("❌ 数据清洗失败")
                return 1
        elif file_ext == '.csv':
            # CSV文件直接复制到中间文件
            if input_file != temp_csv:
                import shutil
                shutil.copy2(input_file, temp_csv)
                print(f"✅ CSV文件已复制到: {temp_csv}")
            else:
                print(f"✅ 输入文件已是目标CSV格式: {temp_csv}")
        else:
            print(f"❌ 错误: 不支持的文件格式 {file_ext}")
            return 1
        
        # 检查清洗后的文件
        if not check_file_exists(temp_csv, "清洗后的CSV文件"):
            print("❌ 数据清洗未生成预期文件")
            return 1
    else:
        print("\n1. 跳过数据清洗步骤")
        if not check_file_exists(temp_csv, "中间CSV文件"):
            print("❌ 中间CSV文件不存在，无法跳过清洗步骤")
            return 1
    
    # 如果只执行清洗，则结束
    if args.only_clean:
        print("\n✅ 数据清洗完成!")
        print(f"输出文件: {temp_csv}")
        return 0
    
    # 步骤2: 数据增强（边读边写）
    print("\n2. 执行数据增强（边读边写模式）...")
    print("⚠️  注意: 这个过程可能需要较长时间，请耐心等待...")
    
    # 构建增强命令
    enhance_command = f'python enhanced_issues_crawler.py "{temp_csv}" -o "{output_file}" --delay {args.delay[0]} {args.delay[1]}'
    
    if not run_command(enhance_command, "GitHub Issues数据增强", show_realtime=True):
        print("❌ 数据增强失败")
        return 1
    
    # 检查最终文件
    if check_file_exists(output_file, "最终增强后的CSV文件"):
        print("\n🎉 所有步骤执行完成!")
        print("\n生成的文件:")
        if not args.skip_clean:
            print(f"  - {temp_csv} (清洗后的基础数据)")
        print(f"  - {output_file} (最终增强数据)")
        
        # 显示统计信息
        try:
            import csv
            with open(output_file, 'r', encoding='utf-8-sig') as f:
                reader = csv.reader(f)
                row_count = sum(1 for row in reader) - 1  # 减去标题行
                print(f"  - 总记录数: {row_count}")
        except:
            pass
            
        return 0
    else:
        print("❌ 数据增强未生成预期文件")
        return 1

if __name__ == "__main__":
    sys.exit(main())