# Smart BI Dashboard with LLM-Powered Analytics

A professional Business Intelligence Dashboard built with Gradio and pandas, featuring natural language query capabilities through an LLM-powered interpreter and secure code execution sandbox.

## Features

### Core BI Functionality (100% Dataset-Agnostic!)
- **Data Upload & Validation**: Support for CSV and Excel files with automatic data type detection
- **Data Exploration**: Comprehensive summary statistics for numeric and categorical columns
- **Interactive Filtering**: Dynamic filters based on column types (numeric ranges, categorical multi-select, date ranges)
- **Visualizations**: Four chart types with Strategy Pattern implementation
  - Time Series plots with aggregation support
  - Distribution plots (histogram/boxplot)
  - Category plots (bar/pie) with aggregation
  - Scatter plots with optional color coding
  - Correlation heatmaps
- **Automated Insights**: Smart auto-detection of key columns for analysis
  - Automatically finds "main value column" (sales, revenue, amounts, etc.)
  - Identifies optimal grouping columns (categories, regions, segments)
  - Detects date columns for trend analysis
  - Works with ANY dataset - e-commerce, HR, finance, healthcare, etc.
- **Export**: CSV export for filtered data, PNG export for visualizations

### Innovative Features
- **Dual-Mode Natural Language Analysis**:
  - **Rule-Based Mode**: Fast, deterministic pattern matching (default)
  - **LLM Mode**: Flexible AI-powered code generation using local Qwen models
  - Choose between speed (rule-based) or flexibility (LLM) directly in the UI
- **Local LLM Integration**: Uses Ollama to run Qwen models locally (0.6B to 8B parameters)
  - No cloud APIs required - 100% private
  - Full control over model selection
  - Side-by-side comparison of approaches
- **Secure Sandbox**: Safe execution of generated code with restricted environment
  - Works for both rule-based and LLM-generated code
  - Blocks imports, file access, dangerous operations
- **Real-time Updates**: Instant feedback on data filtering and visualization

## Project Structure

```
project/
├── app.py                      # Main Gradio interface
├── data_processor.py           # Data loading, profiling, filtering
├── visualizations.py           # Strategy Pattern chart implementations
├── insights.py                 # Automated insights (dataset-agnostic)
├── nl2pandas.py               # Rule-based NL to pandas interpreter
├── nl2pandas_llm.py           # LLM-based NL to pandas interpreter
├── sandbox.py                 # Secure code execution environment
├── utils.py                   # Helper functions
├── test_llm_sandbox.py        # LLM comparison testing tool
├── requirements.txt            # Python dependencies
├── README.md                  # This file
├── CLAUDE.md                  # Claude Code guidance
├── LLM_SETUP.md               # LLM installation guide
├── LLM_DASHBOARD_GUIDE.md     # LLM usage in dashboard
├── QUICK_TEST_GUIDE.md        # Quick LLM testing reference
└── data/
    └── sample1.csv            # Sample retail dataset
```

## Installation

### Prerequisites
- Python 3.8 or higher
- pip package manager

### Setup Instructions

1. Clone or download this project

2. Create a virtual environment (recommended):
```bash
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

## Usage

### Running the Application

Start the Gradio interface:
```bash
python app.py
```

The application will launch in your default browser at `http://localhost:7860`

### Using the Dashboard

#### 1. Data Upload
- Navigate to the "Data Upload" tab
- Click "Choose File" and select a CSV or Excel file
- Click "Load Data" to import the dataset
- View dataset information and preview

#### 2. Summary Statistics
- Go to "Summary Statistics" tab
- Click "Generate Statistics" to see:
  - Numeric column statistics (mean, median, std, quartiles)
  - Categorical column statistics (unique values, mode, top values)
  - Missing values report
- Click "Show Correlation Matrix" for numeric column correlations

#### 3. Interactive Filtering
- Navigate to "Interactive Filtering" tab
- **Numeric Filters**: Select a numeric column and set min/max range
- **Categorical Filters**: Select a categorical column and choose specific values
- Click "Apply" to filter the data
- Click "Reset All Filters" to restore original dataset

#### 4. Visualizations
- Go to "Visualizations" tab
- Select a chart type:
  - **Time Series**: Requires date and value columns, supports aggregation
  - **Distribution**: Shows histogram or boxplot for numeric columns
  - **Category**: Bar or pie chart with optional aggregation
  - **Scatter**: X vs Y plot with optional color coding
- Configure parameters based on your selection
- Click "Create Visualization"
- Export plots as PNG using "Export Plot as PNG" button

#### 5. Automated Insights (Dataset-Agnostic!)
- Navigate to "Insights" tab
- Click "Generate Insights" to see:
  - **Executive Summary**: Auto-detected dataset overview
  - **Top/Bottom Performers**: Based on auto-detected value columns
  - **Trend Analysis**: Using auto-detected date columns
  - **Anomaly Detection**: Statistical outliers in numeric columns
  - **Recommendations**: Data quality and focus areas
- **How it works**:
  - Automatically finds "main value column" by looking for keywords (sales, revenue, amount, price) or largest numeric range
  - Identifies grouping columns with optimal cardinality (2-50 unique values, <30% unique ratio)
  - Detects date columns for time-based analysis
  - Works with ANY dataset structure!

#### 6. Natural Language Analysis (Dual-Mode: Rule-Based + LLM!)
- Go to "Natural Language Analysis" tab
- **Choose your approach**:
  - **Rule-Based (default)**: Fast, reliable, works offline
  - **LLM-Powered**: Check "Use LLM" box, select model (requires Ollama setup)
- Type questions in plain English, such as:
  - Simple: "Show me top 10 products by sales"
  - Medium: "What is the average sales by category?"
  - Complex: "Show categories with sales above the median" (LLM excels here!)
- Click "Analyze" to execute
- View:
  - Which approach was used (🔧 Rule-Based or 🤖 LLM)
  - Generated pandas code
  - Execution results
  - Visualizations (if applicable)
- Click "Show Examples" for query suggestions

**LLM Setup** (Optional - for advanced queries):
See `LLM_DASHBOARD_GUIDE.md` for complete setup instructions:
1. Install Ollama: `brew install ollama`
2. Start Ollama: `ollama serve`
3. Pull a model: `ollama pull qwen2.5:7b`
4. Enable in dashboard and select model!

#### 7. Export
- Navigate to "Export" tab
- Click "Export Current Data to CSV" to save filtered data
- Download the exported file

## Architecture

### Strategy Pattern Implementation

The visualization module (`visualizations.py`) implements the Strategy Pattern with:
- **Abstract Strategy**: `VisualizationStrategy` base class
- **Concrete Strategies**:
  - `TimeSeriesPlotStrategy`
  - `DistributionPlotStrategy`
  - `CategoryPlotStrategy`
  - `ScatterPlotStrategy`
  - `HeatmapStrategy`
- **Context**: `VisualizationContext` class that uses strategies

This design allows for easy addition of new chart types without modifying existing code.

### Natural Language Processing Pipeline

**Rule-Based Mode (Fast):**
1. **User Query** → Natural language input
2. **Pattern Matching** → Keyword-based intent detection
3. **Template Code** → Generates pandas code from templates
4. **Secure Sandbox** → Executes in restricted environment
5. **Result Formatting** → Returns data/visualizations to UI

**LLM Mode (Flexible):**
1. **User Query** → Natural language input
2. **Context Building** → Sends DataFrame metadata to LLM
3. **LLM Generation** → Qwen model generates pandas code
4. **Code Extraction** → Cleans LLM output (removes markdown/explanations)
5. **Secure Sandbox** → Same safe execution environment
6. **Result Formatting** → Returns data/visualizations to UI

Both modes share the same secure sandbox for safety!

### Security Measures

The `SecureSandbox` enforces:
- No `import` statements
- No file system access
- No access to `__builtins__` (restricted subset only)
- Only `df` (DataFrame) and `pd` (pandas) available
- Automatic detection of dangerous operations

## Sample Dataset

The included `sample1.csv` contains retail sales data with:
- **Numeric columns**: Sales, Row ID
- **Categorical columns**: Category, Region, Segment, Ship Mode, State, City
- **Date columns**: Order Date, Ship Date
- **Rows**: 9,994 records

**Note**: This is just ONE example dataset! The dashboard is **100% dataset-agnostic** and works with:
- E-commerce data (products, orders, customers)
- Financial data (transactions, accounts, investments)
- HR data (employees, departments, performance)
- Healthcare data (patients, visits, treatments)
- Any CSV/Excel with numeric, categorical, or date columns!

The insights module intelligently auto-detects appropriate columns for analysis.

## Technical Requirements Met

- ✅ Python 3.8+
- ✅ pandas for data processing
- ✅ Gradio for web interface
- ✅ matplotlib/seaborn for visualizations
- ✅ Strategy Pattern implementation
- ✅ PEP 8 code style
- ✅ Error handling throughout
- ✅ Modular architecture

## Development

### Code Style
Format code with autopep8:
```bash
autopep8 --in-place --aggressive --aggressive *.py
```

Check style compliance:
```bash
flake8 *.py --max-line-length=100
```

### Testing Individual Modules

Test the sandbox:
```bash
python sandbox.py
```

Test the NL interpreter:
```bash
python nl2pandas.py
```

## Project Deliverables

This project includes:

1. **Source Code**: All Python modules with clean, modular structure
2. **Sample Data**: Retail sales dataset for demonstration
3. **Documentation**: This README with comprehensive usage instructions
4. **Design Patterns**: Strategy Pattern implementation for extensibility

## Implemented Innovations

Beyond the base requirements, this project includes:

✅ **Local LLM Integration**: Ollama-powered Qwen models for flexible NL queries
✅ **Dual-Mode Architecture**: User choice between rule-based (fast) and LLM (flexible)
✅ **Dataset-Agnostic Design**: Auto-detection of key columns works with any dataset
✅ **Secure Sandbox**: Safe execution even for LLM-generated code
✅ **Transparent AI**: Shows generated code so users understand what's happening
✅ **Model Selection**: Easy A/B testing of different model sizes (0.6B to 8B)

## Future Enhancements

Potential improvements for future versions:
- Cloud LLM APIs (OpenAI, Anthropic) for users without local compute
- PDF report generation with charts
- Dark mode theme
- User session history and query caching
- SQL query support for databases
- Multi-dataset joins and comparisons
- Dashboard embedding capabilities

## Course Information

This project was developed for CS5130 and meets all requirements:
- Data upload & validation (15%)
- Summary statistics (20%)
- Interactive filtering (20%)
- Four visualization types (30%)
- Insights + Export (15%)
- Code quality & design patterns (bonus)

## License

This project is created for educational purposes.

## Contact

For questions or support, please refer to the technical report or demo video.

---

**Built with:** Python, Gradio, pandas, matplotlib, seaborn
**Design Pattern:** Strategy Pattern for visualizations
**Highlight:** LLM-powered natural language analytics with secure sandbox execution
# CS5130Final_project
