# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

This is a Business Intelligence Dashboard project built with Python, Gradio, and pandas. The application allows users to upload data, explore statistics, apply filters, create visualizations, generate insights, and export results through a web interface.

**Key Innovations**:
1. **Dual-Mode Natural Language Analysis**: Users can choose between rule-based (fast, deterministic) or LLM-powered (flexible, handles complex queries) approaches for converting natural language to pandas code
2. **100% Dataset-Agnostic Design**: The insights module intelligently auto-detects key columns (value columns, grouping columns, date columns) to work with ANY dataset structure
3. **Local LLM Integration**: Uses Ollama to run Qwen models (0.6B to 8B parameters) locally for privacy-preserving AI analysis
4. **Transparent AI**: Shows generated code to users so they understand what's happening under the hood

## Project Structure

The codebase follows a modular architecture:

```
project/
├── app.py                      # Main Gradio interface with dual-mode NL analysis
├── data_processor.py           # Data loading, profiling, and filtering logic
├── visualizations.py           # Strategy Pattern implementation for charts
├── insights.py                 # DATASET-AGNOSTIC insights (auto-detects columns)
├── nl2pandas.py               # Rule-based NL → pandas interpreter (fast)
├── nl2pandas_llm.py           # LLM-based NL → pandas interpreter (flexible)
├── sandbox.py                 # Secure code execution (for both modes)
├── utils.py                   # Column type detection and helper functions
├── test_llm_sandbox.py        # LLM vs rule-based comparison tool
├── requirements.txt            # Includes requests for Ollama API
├── README.md                  # User documentation
├── CLAUDE.md                  # This file
├── LLM_SETUP.md               # Ollama installation guide
├── LLM_DASHBOARD_GUIDE.md     # LLM feature usage in dashboard
├── QUICK_TEST_GUIDE.md        # Quick testing reference
└── data/
    └── sample1.csv            # Sample retail dataset (9,994 rows)
```

## Architecture Principles

### Strategy Pattern for Visualizations

The `visualizations.py` module implements the Strategy Pattern for chart rendering. Each chart type (time series, distribution, category, scatter/heatmap) is a separate strategy class that can be selected and executed at runtime. This is a required design pattern for the course.

### Natural Language Analysis Pipeline (Dual-Mode)

**Rule-Based Mode (nl2pandas.py):**
```
User Query → Keyword matching (top/average/trend/filter patterns)
          → Template-based code generation
          → sandbox.py (execute safely)
          → Return results/visualizations to Gradio
```

**LLM Mode (nl2pandas_llm.py):**
```
User Query → Build context (send DataFrame metadata to LLM)
          → Ollama API call (local Qwen model)
          → Extract and clean generated code
          → sandbox.py (same secure execution)
          → Return results/visualizations to Gradio
```

**Key differences:**
- **Rule-based**: Fast (<0.01s), reliable for predefined patterns, limited to ~10 query types
- **LLM**: Slower (1-3s), flexible, handles complex queries (median filtering, percentiles, coefficient of variation)
- **Both modes** share the same secure sandbox (no imports, no file access, only `df` and `pd` available)

Users can toggle between modes directly in the UI and see which approach was used.

## Development Commands

### Environment Setup
```bash
# Create virtual environment
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### Running the Application
```bash
# Start the Gradio interface
python app.py
```

### Code Quality
```bash
# Format code (PEP 8)
autopep8 --in-place --aggressive --aggressive app.py

# Check style compliance
flake8 app.py --max-line-length=100
```

## Core Requirements Checklist

The project must implement these features to meet course requirements:

1. **Data Upload & Validation** (15%): CSV/Excel upload, shape/dtypes display, preview, error handling
2. **Summary Statistics** (20%): Numeric stats (mean/median/std/quartiles), categorical stats (unique/mode), missing values, correlation matrix
3. **Interactive Filtering** (20%): Auto-generated filters based on column type (numeric ranges, categorical multi-select, date pickers), real-time row count
4. **Four Visualizations** (30%): Time series plot, distribution plot (histogram/boxplot), category plot (bar/pie), scatter plot or correlation heatmap. At least ONE must support aggregation (sum/mean/count/median)
5. **Insights Generation** (10%): Top/bottom performers, basic trend detection, outlier identification using standard deviation
6. **Export Functionality** (5%): Export filtered data to CSV, export at least one visualization to PNG

## Data Requirements

**IMPORTANT: Dashboard is 100% dataset-agnostic!**

The insights module (`insights.py`) auto-detects columns using:
- **Main value column**: Looks for keywords (sales, revenue, amount, price, total, value) or uses column with largest numeric range
- **Grouping columns**: Identifies columns with 2-50 unique values and <30% cardinality ratio
- **Date columns**: Auto-detected by pandas datetime types

This means the dashboard works with:
- E-commerce data (orders, products, customers)
- Financial data (transactions, investments)
- HR data (employees, departments, salaries)
- Healthcare data (patients, visits, treatments)
- Any CSV/Excel with numeric, categorical, or date columns!

Sample dataset (`sample1.csv`) is just ONE example:
- **Numeric columns**: Sales, Row ID
- **Categorical columns**: Category, Region, Segment, Ship Mode, State, City
- **Date columns**: Order Date, Ship Date
- **Rows**: 9,994 records

## Security Considerations

The sandbox executor (`sandbox.py`) must enforce strict security:
- No `import` statements allowed
- No access to `__builtins__` or filesystem operations
- Only `df` (DataFrame) and `pd` (pandas module) are available in execution scope
- Wrap all executions in try-except with clear error messages

## Key Implementation Notes

### General
- Use Gradio `State` to avoid reloading data between interactions
- Auto-detect column types in `utils.py` for generating appropriate filter UIs
- Ensure date columns are parsed as `datetime` during data loading
- All visualizations should support user-selected columns and include titles/labels/legends

### Insights Module (insights.py) - Dataset-Agnostic Design
The insights module uses intelligent column detection in `_auto_detect_columns()`:

```python
def _auto_detect_columns(self):
    # Find main value column - looks for keywords or largest range
    priority_keywords = ['sales', 'revenue', 'amount', 'price', 'total', 'value']
    for keyword in priority_keywords:
        matching = [col for col in numeric_cols if keyword in col.lower()]
        if matching:
            self.main_value_col = matching[0]
            break

    # If no keyword match, use column with largest range
    if self.main_value_col is None and numeric_cols:
        ranges = {col: self.df[col].max() - self.df[col].min() for col in numeric_cols}
        self.main_value_col = max(ranges, key=ranges.get)

    # Find grouping columns (exclude high cardinality like IDs)
    for col in categorical_cols:
        unique_ratio = self.df[col].nunique() / len(self.df)
        if 2 <= self.df[col].nunique() <= 50 and unique_ratio < 0.3:
            self.grouping_cols.append(col)
```

**Why this matters:**
- No hardcoded column names like "Sales", "Category", "Region"
- Works with ANY dataset by finding appropriate columns automatically
- Defensive coding: checks for column existence before use
- Graceful degradation: if no suitable columns found, returns informative messages

### LLM Integration (nl2pandas_llm.py)
- Sends DataFrame metadata (shape, columns, sample data) to LLM for context-aware generation
- Cleans LLM output by removing markdown fences, explanations, and comments
- Uses same sandbox as rule-based mode for security
- Requires Ollama server running locally (localhost:11434)

## Testing Approach

### Core Features Testing
1. Upload a sample CSV/Excel file
2. Verify summary statistics display correctly (now in side-by-side layout)
3. Test each filter type (numeric, categorical, date)
4. Generate all four chart types with different column selections
5. Test aggregation methods where supported
6. Verify insights are meaningful and accurate (test with different datasets!)
7. Test CSV and PNG export functionality

### Natural Language Testing
8. **Rule-based queries** (leave "Use LLM" unchecked):
   - "Show me top 10 by [column]"
   - "What is the average [column] by [category]"
   - "Show trend over time"
   - Verify fast execution (<0.01s)

9. **LLM queries** (check "Use LLM", select model):
   - Simple: "Show top 5 rows"
   - Medium: "What are top 3 regions by average sales?"
   - Complex: "Show categories with sales above the median"
   - Verify slower but more flexible (1-3s)
   - Compare results with rule-based mode

10. **Sandbox security** (both modes):
    - Verify code blocks `import` statements
    - Check no file system access
    - Ensure errors are caught gracefully

### Dataset-Agnostic Testing
11. Test insights module with different datasets:
    - Upload dataset WITHOUT "Sales" column → verify it finds alternative value column
    - Upload dataset WITHOUT "Category" column → verify it finds alternative grouping columns
    - Check that insights still generate meaningful results

### LLM Setup Testing
12. Test Ollama integration:
    - Verify connection error message when Ollama not running
    - Test model dropdown (qwen3:0.6b, qwen3:1.7b, qwen2.5:7b, etc.)
    - Use `test_llm_sandbox.py` for side-by-side comparison

## Deliverables

The project requires three submissions:
1. **Code (Gradescope)**: ZIP with all source files, requirements.txt, README.md, and sample data
2. **Technical Report (Canvas)**: 5-6 pages covering system architecture, Strategy Pattern explanation, pandas usage, AI tools usage, testing
3. **Demo Video (Canvas)**: 10 minutes max (4-5 min code walkthrough, 5-6 min live demo)

## Bonus Features Implemented

Beyond base requirements, this project demonstrates:

✅ **Local LLM Integration** (`nl2pandas_llm.py`)
- Ollama-based local LLM execution (Qwen models)
- Context-aware prompting with DataFrame metadata
- Code extraction and cleaning from LLM output

✅ **Dual-Mode Architecture** (`app.py`)
- User-selectable approach (rule-based vs LLM)
- Model selection dropdown (0.6B to 8B parameters)
- Transparent comparison of both approaches

✅ **Dataset-Agnostic Design** (`insights.py`)
- Auto-detection of key columns using heuristics
- Works with ANY CSV/Excel structure
- Graceful degradation for missing column types

✅ **Comprehensive Testing Tools** (`test_llm_sandbox.py`)
- Side-by-side comparison framework
- Benchmark suite with 10 test queries
- Interactive mode for manual testing

✅ **Security-First Design** (`sandbox.py`)
- Same sandbox for rule-based AND LLM-generated code
- No security compromise for flexibility

These innovations demonstrate understanding of:
- LLM integration best practices
- Production-ready AI systems (hybrid approach)
- Quantitative evaluation methodology
- Security in AI code generation
- Dataset-agnostic software design
