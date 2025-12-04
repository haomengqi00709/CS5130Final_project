# Smart BI Dashboard with LLM-Powered Pandas Sandbox  
**Project Plan (English Version)**

## 1. Project Overview
This project aims to build an interactive Business Intelligence Dashboard using **Gradio**, **pandas**, and an **LLM-powered Pandas interpreter** that allows users to analyze data using natural language commands.  

Compared to a standard BI dashboard, this solution integrates an intelligent analysis module that converts human language into executable pandas code inside a secure Python sandbox. This enables non-technical users to perform complex analytics without writing code manually.

The dashboard will support:
- Data upload (CSV/Excel)
- Automated data profiling
- Interactive filtering
- Four mandatory visualization types
- Automated insights
- CSV/PNG export
- **Natural language data analysis via LLM → Pandas → Sandbox** (highlight feature)

---

## 2. Dataset Requirements
The dataset used must contain:
- **Numeric columns** (e.g., Sales, Quantity)
- **Categorical columns** (e.g., Category, Region)
- **Date columns** (e.g., Order Date)
- Minimum ~1000 rows
- Clean enough to avoid excessive preprocessing

Recommended dataset:  
**Retail Sales / Superstore-style dataset**, containing:
- Order Date, Segment, Region
- Category, Sub-category
- Sales amount

This dataset perfectly supports all BI functions and natural language analysis.

---

## 3. System Architecture

### 3.1 High-Level Components
project/
│
├── app.py # Main Gradio interface
├── data_processor.py # Data loading, profiling, filtering
├── visualizations.py # Strategy Pattern chart engine
├── insights.py # Automated insights generation
├── nl2pandas.py # LLM-like natural language → pandas code
├── sandbox.py # Secure Python code execution
├── utils.py # Column typing, helpers
├── requirements.txt
├── README.md
└── data/
├── sample1.csv
└── sample2.csv

shell
Copy code

### 3.2 Architecture Diagram
User Input
│
│ Natural Language Query
▼
[NL2Pandas Interpreter]
│ Generates Pandas Code
▼
[Secure Sandbox Executor]
│ Executes code with df
▼
[Result or Visualization]
│
▼
Displayed in Gradio Chat/Output

markdown
Copy code

---

## 4. Functional Requirements

### 4.1 Mandatory BI Features (as required by course)
1. **Data Upload & Preview**
2. **Summary Statistics**
   - Numeric stats (mean, median, std…)
   - Categorical stats
   - Missing value report
   - Correlation matrix
3. **Interactive Filtering**
   - Numeric range sliders
   - Multi-select categorical filters
   - Date range filters
4. **Four Visualization Types**
   - Time series plot
   - Distribution plot
   - Category bar/pie chart
   - Scatter plot or heatmap
5. **Insights**
   - Top/bottom performers
   - Trend detection
6. **Export**
   - Export filtered data as CSV
   - Export visualizations as PNG
7. **Design Patterns**
   - Use Strategy Pattern for chart rendering

---

## 5. Highlight Feature:  
# **LLM-Powered Pandas Sandbox**

This is the differentiator that makes the project innovative.

### 5.1 Objective
Allow the user to run queries like:
- “Show me monthly sales trends.”
- “Top 10 products by sales.”
- “Sales in California in 2017.”

System converts these to pandas code automatically.

### 5.2 NL2Pandas Interpreter
Rule-based or LLM-assisted pattern matcher:
- Parse intents: `top`, `trend`, `filter`, `distribution`
- Parse key fields: Category, Region, Sales
- Parse numbers: “top 5”
- Generate safe pandas code string

Example output:
```python
result = df.groupby("Category")["Sales"].sum().sort_values(ascending=False).head(5)
5.3 Security Sandbox
Executes generated code under restrictions:

No builtins

No imports

Only df, pd are available

Safe error handling

5.4 Integration with Gradio
A dedicated tab:

Textbox for natural language

Returned output or plotted figure

6. Development Timeline
Week 1 – Core BI Foundation
File upload

Preview

Summary statistics

Basic filtering UI

Week 2 – Visualizations + Strategy Pattern
Implement 4 chart types

Add aggregation selection

Export PNG

Week 3 – Insights + Advanced UX
Top/bottom logic

Trend analysis

Executive summary text generation

Week 4 – LLM Sandbox + Final Integration
Implement NL2Pandas interpreter

Implement sandbox executor

Add Gradio tab for natural language analysis

Full system testing

Prepare report + demo video

7. Risks & Mitigations
Risk	Mitigation
Natural language parsing ambiguity	Use rule-based patterns + keyword extraction
Code execution security	Strict sandbox environment without builtins
Data too dirty	Pre-validate schema and parse dates
Performance issues	Use Gradio State and avoid reloading data

8. Future Improvements
Real LLM integration via OpenAI or HuggingFace API

Automatic report generation (PDF)

Dashboard themes (dark mode)

User session history

SQL query module

Multi-dataset comparison

9. Conclusion
This project not only fulfills all the BI Dashboard requirements, but also adds an innovative LLM-driven data analysis module. The final product combines data visualization, automated insights, natural language analytics, and secure code execution—making it significantly more advanced and user-friendly than a traditional dashboard.

# 🇨🇳 **plan.md（中文版）**

```markdown
# 智能 BI 仪表盘 + LLM 驱动 Pandas 沙箱  
**项目计划书（中文版）**

## 1. 项目概述
本项目旨在利用 **Gradio + pandas** 构建一个交互式的商业智能（BI）仪表盘，并加入一个创新模块：  
**自然语言 → LLM 解析 → Pandas 代码 → 沙箱执行 → 返回结果/图表**

传统 BI 仪表盘只能做过滤和可视化，而本项目通过加入智能数据分析，使用户能够用纯自然语言完成复杂的数据分析任务。

主要功能包括：
- 数据上传  
- 自动数据概况  
- 交互式过滤  
- 四类可视化图表  
- 自动 Insights  
- CSV/PNG 导出  
- ⭐ **自然语言数据分析（本项目亮点）**

---

## 2. 数据要求
项目对数据没有强制规定，但要求至少包含：

- **数值列**（如 Sales、Quantity）
- **分类列**（如 Category、Region）
- **日期列**（如 Order Date）
- 行数在 1000 行以上
- 数据结构干净

推荐使用 **零售/电商销售数据（Superstore 风格）**，非常适合 BI 和自然语言分析。

---

## 3. 系统架构设计

### 3.1 整体结构
project/
│
├── app.py # Gradio 主界面
├── data_processor.py # 数据加载、概况、过滤
├── visualizations.py # 图表策略模式
├── insights.py # 自动洞察
├── nl2pandas.py # 自然语言 → pandas 代码
├── sandbox.py # 安全执行 pandas 代码
├── utils.py # 工具函数
├── requirements.txt
├── README.md
└── data/
├── sample1.csv
└── sample2.csv

shell
Copy code

### 3.2 架构流程图
用户输入自然语言
│
▼
[NL2Pandas 自然语言解析器]
│ 生成 pandas 代码
▼
[安全沙箱执行器 Sandbox]
│ 使用 df 安全执行
▼
返回结果或图表并在 Gradio 显示

markdown
Copy code

---

## 4. 功能需求说明

### 4.1 必须实现的 BI 功能
根据课程要求：

1. **数据上传与预览**
2. **Summary Statistics**
   - 数值列统计
   - 分类列统计
   - 缺失值报告
   - 相关性矩阵
3. **交互式过滤**
   - 数值范围选择
   - 分类多选过滤
   - 日期范围
4. **四类可视化**
   - 时间序列图
   - 分布图
   - 类别图（bar/pie）
   - 散点图或热力图
5. **Insights**
   - Top/Bottom 排名
   - 趋势检测
6. **导出功能**
   - CSV
   - PNG
7. **Strategy Pattern**
   - 用于图表模块

---

## 5. 核心亮点功能：  
# **LLM 驱动 Pandas 沙箱分析模块**

这是本项目中最主要的创新点。

### 5.1 目标
让用户可以直接输入：

- “展示 2017 年每月销售额趋势”
- “按类别显示 top 5”
- “过滤加州 2016 年的订单”

系统自动生成 pandas 操作并执行。

### 5.2 自然语言解析器（nl2pandas.py）
采用关键词 + 模板匹配的方式解析自然语言：

解析要素：
- 意图（top、趋势、分布等）
- 指标（Sales）
- 分组字段（Category, Region）
- 数值（top 5）
- 过滤条件

输出示例：
```python
result = df.groupby("Category")["Sales"].sum().sort_values(ascending=False).head(5)
5.3 沙箱执行（sandbox.py）
执行生成的代码时需完全隔离：

禁止 import

禁止访问文件系统

禁止使用危险 builtins

仅允许 df 和 pd

5.4 Gradio 集成
建立一个 “LLM Analysis” 标签页：

输入框（自然语言）

显示结果表或图表

6. 开发时间计划
第 1 周：基础 BI 功能
文件上传

数据概览

Summary Statistics

基础过滤界面

第 2 周：可视化 + 策略模式
四类图表

聚合方法

导出 PNG

第 3 周：Insights + UX 强化
Top/Bottom

趋势分析

自动 Summary 文本生成

第 4 周：自然语言分析模块
NL2Pandas 实现

沙箱执行器

Gradio 集成

全系统测试

撰写报告 + Demo 视频

7. 风险与应对
风险	解决方案
自然语言复杂度高	使用关键词匹配 + 模板法
沙箱不安全	禁止 builtins 与 import
日期格式错误	预处理统一为 datetime
大数据量性能慢	Gradio State 避免重复加载

8. 未来可扩展方向
真正使用大模型 API（OpenAI/HF）

自动生成 PDF 报告

可视化主题切换（Dark Mode）

用户会话存储

SQL 查询支持

多数据集对比

9. 总结
本项目在满足课程全部要求的基础上，进一步加入了一个创新的AI分析模块，使仪表盘具备自然语言分析能力。最终系统将融合数据可视化、自动洞察、智能分析与安全沙箱执行，成为一个比传统 BI 工具更智能、更易用的轻量化智能分析平台。