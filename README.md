# GitHub Issues 数据增强爬虫

这是一个用于增强GitHub Issues数据的Python爬虫项目。支持从GitHub Project导出的TSV数据开始，自动清洗和增强数据，最终生成包含完整信息的CSV文件。

## 🚀 快速开始

### 环境要求
- Python 3.6+
- 网络连接

### 安装依赖
```bash
pip install -r requirements.txt
```

### 基本使用

#### 一键执行完整流程（推荐）
```bash
python main.py "Sogrey's 人工智能面经库 - Backlog.tsv"
```

这将自动执行以下步骤：
1. 检查必要文件是否存在
2. 执行TSV到CSV的数据清洗
3. 执行GitHub Issues数据增强爬取（边读边写模式，实时进度显示）
4. 生成最终的增强数据文件

#### 生成分类汇总表格
```bash
# 根据Status分类生成Markdown表格
python generate_markdown_table.py enhanced_data.csv -o issues_by_category.md --stats
```

#### 单独执行各步骤
```bash
# 1. 仅执行数据清洗
python main.py input.tsv --only-clean

# 2. 仅执行数据增强（需要先有CSV文件）
python enhanced_issues_crawler.py input.csv -o output.csv

# 3. 生成分类表格
python generate_markdown_table.py enhanced_data.csv -o table.md
```

## 📋 功能特性

### 🔄 自动格式处理
- **智能识别**：自动检测TSV或CSV格式
- **无缝转换**：TSV文件自动转换为标准CSV格式
- **数据清洗**：提取有效的三列数据（Title, URL, Status）

### 🕷️ 智能爬虫
- **信息提取**：从GitHub Issues页面提取issue编号和标签
- **边读边写**：每处理一条记录立即写入磁盘，数据安全有保障
- **实时进度**：可视化进度条，实时显示处理状态
- **反爬保护**：1-5秒随机延时，避免触发限制
- **错误处理**：网络异常自动跳过，不影响整体处理

### 📊 数据增强
- **Issue编号**：提取如"#640"格式的编号
- **标签信息**：提取所有相关标签，用`|`分隔
- **状态分类**：保留原有的分类信息
- **标准格式**：输出标准CSV格式，便于后续处理

### 📋 分类汇总
- **自动分类**：根据Status字段自动分类
- **Markdown表格**：生成标准的Markdown表格格式
- **统计信息**：显示各分类的详细统计数据
- **链接格式**：自动生成`[#issue](url) title`格式的链接

## 📁 项目结构

```
AI-QA-issues/
├── main.py                           # 主程序脚本（完整流程）
├── convert_tsv_to_csv.py             # TSV转换脚本
├── enhanced_issues_crawler.py        # GitHub Issues数据增强爬虫
├── generate_markdown_table.py       # Markdown表格生成脚本
├── requirements.txt                  # 依赖包列表
├── README.md                         # 项目说明文档
├── 使用说明.md                       # 详细使用说明
├── github_issues_enhanced_plan.md    # 项目计划文档
├── Sogrey's 人工智能面经库 - Backlog.tsv  # 示例TSV数据
├── Sogrey's 人工智能面经库 - Backlog.csv  # 清洗后的CSV数据
└── issues_by_category.md             # 分类汇总表格
```

## 📝 输入输出格式

### 输入格式

#### TSV格式（推荐）
- 文件扩展名：`.tsv`
- 分隔符：Tab制表符
- 必需列：Title（第1列）、URL（第2列）、Status（第4列）

#### CSV格式
- 文件扩展名：`.csv`
- 必需列：Title, URL, Status

### 输出格式

生成的CSV文件包含5列：

| 列名 | 说明 | 示例 |
|------|------|------|
| Title | 问题标题 | "Transformer训练时学习率和Dropout的设定？" |
| issueNumber | Issue编号 | "#640" |
| URL | GitHub链接 | "https://github.com/Sogrey/AI-QA/issues/640" |
| labels | 标签（\|分隔）| "Dropout设定\|Transformer训练\|学习率设定" |
| Status | 状态分类 | "基础理论" |

## 🛠️ 命令行参数

### 主程序（main.py）参数说明

| 参数 | 类型 | 说明 | 默认值 |
|------|------|------|--------|
| `-i, --input` | 可选 | 输入文件路径（.tsv或.csv） | `Sogrey's 人工智能面经库 - Backlog.tsv` |
| `-o, --output` | 可选 | 最终输出文件路径 | `AI_QA_issues_enhanced.csv` |
| `--temp-csv` | 可选 | 中间CSV文件路径 | `AI_QA_issues_backlog.csv` |
| `--delay` | 可选 | 爬虫延时范围（秒） | `2 5` |
| `--skip-clean` | 标志 | 跳过数据清洗步骤 | - |
| `--only-clean` | 标志 | 仅执行数据清洗 | - |
| `--verbose` | 标志 | 显示详细输出信息 | - |
| `-h, --help` | 标志 | 显示帮助信息 | - |

### 使用示例

#### 基本使用
```bash
# 使用默认设置执行完整流程
python main.py

# 显示帮助信息
python main.py -h
```

#### 指定文件
```bash
# 指定输入文件
python main.py -i "my_data.tsv"

# 指定输入和输出文件
python main.py -i "input.tsv" -o "my_result.csv"

# 指定所有文件路径
python main.py -i "data.tsv" -o "final.csv" --temp-csv "temp.csv"
```

#### 控制处理流程
```bash
# 仅执行数据清洗
python main.py --only-clean

# 跳过数据清洗（假设CSV已存在）
python main.py --skip-clean

# 设置爬虫延时范围（3-8秒）
python main.py --delay 3 8

# 显示详细信息
python main.py --verbose
```

#### 组合使用
```bash
# 处理自定义TSV文件，设置延时，显示详细信息
python main.py -i "custom.tsv" -o "result.csv" --delay 3 8 --verbose

# 仅清洗自定义文件
python main.py -i "data.tsv" --temp-csv "clean_data.csv" --only-clean
```

### 单独脚本使用

#### 数据清洗脚本（convert_tsv_to_csv.py）
```bash
python convert_tsv_to_csv.py input.tsv output.csv
```

#### 数据增强脚本（enhanced_issues_crawler.py）
```bash
python enhanced_issues_crawler.py input.csv -o output.csv --delay 1 3
```

#### 分类表格生成脚本（generate_markdown_table.py）
```bash
# 输出到控制台
python generate_markdown_table.py enhanced_data.csv

# 保存到文件并显示统计
python generate_markdown_table.py enhanced_data.csv -o table.md --stats

# 仅显示统计信息
python generate_markdown_table.py enhanced_data.csv --stats
```

| 参数 | 说明 | 示例 |
|------|------|------|
| `input_file` | 输入CSV文件（必需）| `enhanced_data.csv` |
| `-o, --output` | 输出Markdown文件 | `-o issues_table.md` |
| `--stats` | 显示统计信息 | `--stats` |

## 🔧 工作流程

1. **文件检测** → 自动识别TSV或CSV格式
2. **数据转换** → TSV文件自动转换为CSV（提取有效列）
3. **网页爬取** → 访问每个GitHub Issues URL
4. **信息提取** → 提取issue编号和标签信息
5. **数据保存** → 生成增强后的CSV文件
6. **清理临时文件** → 自动删除处理过程中的临时文件

## 📊 数据来源

本项目主要处理从以下来源导出的数据：
- **GitHub Project**: https://github.com/users/Sogrey/projects/5
- **仓库**: https://github.com/Sogrey/AI-QA
- **数据类型**: 人工智能面试题库

## ⚠️ 注意事项

### 网络和延时
- **延时设置**：默认2-5秒随机延时，避免触发GitHub反爬机制
- **网络稳定**：建议在网络稳定的环境下运行
- **大量数据**：处理大量数据时建议适当增加延时范围

### 数据处理
- **备份数据**：处理前建议备份原始数据
- **编码支持**：完全支持中文内容
- **错误恢复**：网络异常时自动跳过，不影响整体处理

### 页面结构
- **适应性强**：使用多重选择器适应GitHub页面结构变化
- **更新维护**：如页面结构大幅变化，可能需要更新选择器

## 📈 处理效果

### 统计信息
脚本会显示详细的处理统计：
- 总处理记录数
- 成功提取issue编号的记录数
- 成功提取标签的记录数
- 处理时间和速度

### 示例输出
```
✅ 成功保存增强后的CSV文件: AI_QA_issues_enhanced.csv
总共处理了 172 条记录
成功提取issue number的记录: 172/172
成功提取labels的记录: 168/172
🗑️  已清理临时文件: temp_converted.csv
🎉 处理完成!
```

## 🤝 贡献

欢迎提交Issue和Pull Request来改进这个项目！

### 开发建议
- 遵循PEP 8代码规范
- 添加适当的注释和文档
- 测试新功能的兼容性

## 📄 许可证

本项目采用MIT许可证 - 详见LICENSE文件

## 🔗 相关链接

- [项目仓库](https://github.com/Sogrey/AI-QA)
- [GitHub Project](https://github.com/users/Sogrey/projects/5)
- [详细使用说明](使用说明.md)
- [项目计划文档](github_issues_enhanced_plan.md)

---

**作者**: Sogrey  
**更新时间**: 2025年8月16日