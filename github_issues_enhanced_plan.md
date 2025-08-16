# GitHub Issues 数据增强爬虫计划

## 项目概述

这是一个用于增强GitHub Issues数据的Python爬虫项目。通过从GitHub Project导出的TSV数据开始，逐步清洗和增强数据，最终生成包含完整信息的CSV文件。

## 工作流程

### 第一步：数据导出
- 用户从GitHub Project (https://github.com/users/Sogrey/projects/5) 手动导出所有issues数据
- 导出格式：TSV文件（Tab分隔值）
- 文件名：`Sogrey's 人工智能面经库 - Backlog.tsv`

### 第二步：数据清洗
使用 `convert_tsv_to_csv.py` 脚本进行数据清洗：

**输入**：TSV文件（包含8列：Title, URL, Assignees, Status, Priority, Estimate, Size, Iteration）

**处理**：
- 只保留有效的三列：Title, URL, Status
- 转换为标准CSV格式
- 使用UTF-8编码

**输出**：`AI_QA_issues_backlog.csv`

```csv
Title,URL,Status
说说Python常见的列表推导式？,https://github.com/Sogrey/AI-QA/issues/38,Python基础
...
```

### 第三步：数据增强
使用 `enhanced_issues_crawler.py` 脚本进行数据增强：

**输入**：`AI_QA_issues_backlog.csv`

**处理**：
- 逐行读取CSV数据
- 访问每个GitHub Issues URL
- 从页面中爬取：
  - `issueNumber`：如 "#640"
  - `labels`：如 ["Dropout设定","Transformer训练","学习率设定"]

**输出**：`AI_QA_issues_enhanced.csv`

```csv
Title,issueNumber,URL,labels,Status
Transformer训练时学习率和Dropout的设定？,#640,https://github.com/Sogrey/AI-QA/issues/640,Dropout设定|Transformer训练|学习率设定,基础理论
...
```

## 文件说明

### 核心脚本

1. **convert_tsv_to_csv.py**
   - 功能：TSV到CSV的数据清洗
   - 输入：TSV文件
   - 输出：清洗后的CSV文件（3列）

2. **enhanced_issues_crawler.py**
   - 功能：从GitHub页面爬取详细信息
   - 输入：基础CSV文件
   - 输出：增强后的CSV文件（5列）

### 数据文件

1. **Sogrey's 人工智能面经库 - Backlog.tsv**
   - 从GitHub Project导出的原始数据

2. **AI_QA_issues_backlog.csv**
   - 清洗后的基础数据（3列）

3. **AI_QA_issues_enhanced.csv**
   - 最终的增强数据（5列）

## 技术特性

### 爬虫特性
- **反爬机制规避**：2-5秒随机延时
- **错误处理**：网络异常和解析异常处理
- **多重选择器**：适应GitHub页面结构变化
- **进度显示**：实时显示处理进度

### 数据处理
- **编码处理**：UTF-8编码，支持中文
- **数据验证**：URL格式验证
- **容错处理**：无效数据跳过处理

## 使用方法

### 环境准备
```bash
pip install requests beautifulsoup4
```

### 执行步骤

1. **数据清洗**
```bash
python convert_tsv_to_csv.py
```

2. **数据增强**
```bash
python enhanced_issues_crawler.py
```

## 输出格式

最终的CSV文件包含以下字段：

| 字段 | 说明 | 示例 |
|------|------|------|
| Title | 问题标题 | "Transformer训练时学习率和Dropout的设定？" |
| issueNumber | Issue编号 | "#640" |
| URL | GitHub链接 | "https://github.com/Sogrey/AI-QA/issues/640" |
| labels | 标签列表 | "Dropout设定\|Transformer训练\|学习率设定" |
| Status | 状态分类 | "基础理论" |

## 注意事项

1. **请求频率**：脚本已设置2-5秒随机延时，避免触发GitHub反爬机制
2. **网络稳定性**：建议在网络稳定的环境下运行
3. **数据备份**：处理前建议备份原始数据
4. **页面结构**：如果GitHub页面结构发生变化，可能需要更新选择器

## 扩展功能

可以根据需要添加以下功能：
- 多线程处理（需控制请求频率）
- 断点续传功能
- 数据统计和分析
- 可视化界面