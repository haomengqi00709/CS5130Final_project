✅ BI Dashboard Project — Requirements Summary（最清晰版本）
🎯 Overall Goal

Build a professional Business Intelligence Dashboard using Gradio + pandas, allowing users to:

Upload data

Explore statistics

Filter data

Visualize results

Generate insights

Export data/graphs

Everything runs in a clean web interface.

🧩 Core Requirements
1️⃣ Data Upload & Validation（15%）

Your dashboard must allow users to:

Upload CSV or Excel

Display dataset info:

shape (rows/columns)

column names

dtypes

Preview first/last N rows

Handle errors cleanly
(“Invalid file format”, “Error reading file”…)

2️⃣ Data Exploration & Summary Statistics（20%）

Your dashboard must include automated data profiling:

Numeric columns →

mean

median

std

min/max

quartiles

Categorical columns →

unique values count

value counts

mode

Also include:

Missing values report

Correlation matrix

3️⃣ Interactive Filtering（20%）

Your filtering UI must be automatically generated based on column type:

Numeric: range slider or min/max

Categorical: multi-select dropdown

Date: date range picker

Must include:

Real-time row count after filters

Preview of filtered dataset

4️⃣ Visualizations（30%）

You must build at least 4 chart types, with user-selected columns:

Time Series Plot

Distribution Plot（histogram or boxplot）

Category Plot（bar or pie）

Scatter Plot OR Correlation Heatmap

Additional requirements:

Must support:

titles, labels, legends

At least ONE chart must support aggregation method:

sum / mean / count / median

Users select:

chart type

columns

aggregation (if supported)

5️⃣ Insights Generation（10%）

Automatically detect:

Top/Bottom performers

Basic trends or anomalies

Examples:

top 5 categories by sales

sales increased vs previous months

outliers using std

6️⃣ Export Functionality（5%）

System must support:

Export filtered data to CSV

Export at least one visualization to PNG

🏗️ Project Deliverables

You must submit three separate items:

📦 1. Code (Gradescope) 10% of grade

Submit ZIP containing:

project/
│ app.py
│ data_processor.py
│ visualizations.py
│ insights.py
│ utils.py
│ requirements.txt
│ README.md
└ data/
   sample1.csv
   sample2.csv


Evaluation includes:

All features work

Clean code

Modular structure

PEP 8

Error handling

📘 2. Technical Report (Canvas) 10% of grade

Length: 5–6 pages
Must include:

Executive Summary

Problem Statement & Use Cases

System Architecture & Design

include diagram

explain Strategy Pattern

Data Processing with pandas

Visualization Strategy

AI Tools Usage

Testing & Future Enhancements

🎥 3. Demo Video (Canvas) 10% of grade

Max length: 10 minutes

Part A — Code Walkthrough (4–5 min)

Project structure

Strategy Pattern

Key functions

Data filtering logic

Error handling

Part B — Application Demo (5–6 min)

Upload data

Summary statistics

Filtering

4 chart types

Insights

Export features

One interesting insight

What you learned

🧱 Technical Requirements

Python 3.8+

pandas

Gradio

matplotlib / seaborn / plotly（任意）

PEP 8 style

Strategy Pattern must appear (usually in chart module)

🔍 Grading Breakdown
Component	Weight
Data upload	10%
Statistics	15%
Filtering	20%
Visualization	30%
Insights + Export	10%
Code Quality	15%