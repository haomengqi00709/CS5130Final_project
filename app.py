"""
Main Gradio application for BI Dashboard
"""
import gradio as gr
import pandas as pd
import matplotlib.pyplot as plt
import os

from data_processor import DataProcessor
from visualizations import VisualizationContext
from insights import InsightsGenerator
from sandbox import SecureSandbox
from nl2pandas import NL2PandasInterpreter
from nl2pandas_llm import NL2PandasLLM


# Global state
data_processor = DataProcessor()
viz_context = VisualizationContext()


def load_data(file):
    """Load data from uploaded file"""
    if file is None:
        return "Please upload a file", "", ""

    success, message, info = data_processor.load_data(file.name)

    if success:
        preview = data_processor.get_preview(10, head=True)
        info_text = f"""
**Dataset Information:**
- Rows: {info['shape'][0]:,}
- Columns: {info['shape'][1]}
- Memory Usage: {info['memory_usage']}

**Columns:** {', '.join(info['columns'][:10])}{'...' if len(info['columns']) > 10 else ''}
        """
        return message, info_text, preview
    else:
        return message, "", ""


def get_summary_stats():
    """Get summary statistics"""
    if data_processor.df is None:
        return None, None, None, "Please load data first"

    summary = data_processor.get_summary_statistics()

    # Format numeric statistics
    numeric_df = pd.DataFrame(summary['numeric']).T if summary['numeric'] else pd.DataFrame()

    # Format categorical statistics as DataFrame
    categorical_data = []
    for col, stats in summary['categorical'].items():
        categorical_data.append({
            'Column': col,
            'Unique Values': stats['unique_count'],
            'Mode': str(stats['mode'])[:50],  # Truncate long values
            'Most Common': ', '.join([f"{k}({v})" for k, v in list(stats['top_5_values'].items())[:3]])
        })

    categorical_df = pd.DataFrame(categorical_data) if categorical_data else pd.DataFrame()

    # Format missing values
    missing_df = pd.DataFrame(summary['missing_values']).T
    # Only show columns with missing values
    if not missing_df.empty:
        missing_df = missing_df[missing_df['Missing Count'] > 0]

    status = f"✅ Statistics generated for {len(data_processor.df):,} rows"

    return numeric_df, categorical_df, missing_df, status


def get_correlation():
    """Get correlation matrix"""
    if data_processor.df is None:
        return None, "Please load data first"

    summary = data_processor.get_summary_statistics()

    if summary['correlation'] is not None:
        # Create heatmap
        viz_context.set_strategy('heatmap')
        fig = viz_context.create_visualization(data_processor.df)
        return fig, "Correlation matrix generated"
    else:
        return None, "Not enough numeric columns for correlation analysis"


def update_filter_ui():
    """Update filter UI based on loaded data"""
    if data_processor.df is None or data_processor.column_types is None:
        return gr.update(choices=[]), gr.update(choices=[]), gr.update(choices=[])

    numeric_cols = data_processor.column_types['numeric']
    categorical_cols = data_processor.column_types['categorical']
    datetime_cols = data_processor.column_types['datetime']

    return (
        gr.update(choices=numeric_cols, value=None),
        gr.update(choices=categorical_cols, value=None),
        gr.update(choices=datetime_cols, value=None)
    )


def apply_numeric_filter(column, min_val, max_val):
    """Apply numeric filter"""
    if column and data_processor.df is not None:
        filters = {'numeric': {column: (min_val, max_val)}}
        filtered_df = data_processor.apply_filters(filters)
        return f"Filtered to {len(filtered_df):,} rows", filtered_df.head(20)
    return "Please select a column", None


def apply_categorical_filter(column, values):
    """Apply categorical filter"""
    if column and values and data_processor.df is not None:
        filters = {'categorical': {column: values}}
        filtered_df = data_processor.apply_filters(filters)
        return f"Filtered to {len(filtered_df):,} rows", filtered_df.head(20)
    return "Please select a column and values", None


def get_categorical_values(column):
    """Get unique values for a categorical column"""
    if column and data_processor.df is not None:
        values = sorted(data_processor.df[column].dropna().unique().tolist())
        return gr.update(choices=values, value=[])
    return gr.update(choices=[], value=[])


def reset_all_filters():
    """Reset all filters"""
    if data_processor.df is not None:
        data_processor.reset_filters()
        return f"Filters reset. Showing all {len(data_processor.df):,} rows", data_processor.df.head(20)
    return "No data loaded", None


def create_visualization(chart_type, param1, param2, param3, aggregation):
    """Create visualization based on user selection"""
    if data_processor.df is None:
        return None, "Please load data first"

    try:
        if chart_type == "Time Series":
            if not param1 or not param2:
                return None, "Please select date column and value column"
            viz_context.set_strategy('time_series')
            fig = viz_context.create_visualization(
                data_processor.df,
                date_col=param1,
                value_col=param2,
                aggregation=aggregation
            )
            return fig, f"Time series plot created: {param2} over {param1}"

        elif chart_type == "Distribution":
            if not param1:
                return None, "Please select a column"
            viz_context.set_strategy('distribution')
            fig = viz_context.create_visualization(
                data_processor.df,
                column=param1,
                plot_type=param2 if param2 else 'histogram'
            )
            return fig, f"Distribution plot created for {param1}"

        elif chart_type == "Category":
            if not param1:
                return None, "Please select a category column"
            viz_context.set_strategy('category')
            fig = viz_context.create_visualization(
                data_processor.df,
                category_col=param1,
                value_col=param2 if param2 else None,
                plot_type=param3 if param3 else 'bar',
                aggregation=aggregation
            )
            return fig, f"Category plot created for {param1}"

        elif chart_type == "Scatter":
            if not param1 or not param2:
                return None, "Please select X and Y columns"
            viz_context.set_strategy('scatter')
            fig = viz_context.create_visualization(
                data_processor.df,
                x_col=param1,
                y_col=param2,
                color_col=param3 if param3 else None
            )
            return fig, f"Scatter plot created: {param2} vs {param1}"

        else:
            return None, "Invalid chart type"

    except Exception as e:
        return None, f"Error creating visualization: {str(e)}"


def update_viz_params(chart_type):
    """Update visualization parameters based on chart type"""
    if data_processor.df is None or data_processor.column_types is None:
        return gr.update(), gr.update(), gr.update(), gr.update()

    numeric_cols = data_processor.column_types['numeric']
    categorical_cols = data_processor.column_types['categorical']
    datetime_cols = data_processor.column_types['datetime']

    if chart_type == "Time Series":
        return (
            gr.update(label="Date Column", choices=datetime_cols, visible=True),
            gr.update(label="Value Column", choices=numeric_cols, visible=True),
            gr.update(visible=False),
            gr.update(visible=True, value="sum")
        )
    elif chart_type == "Distribution":
        return (
            gr.update(label="Column", choices=numeric_cols, visible=True),
            gr.update(label="Plot Type", choices=["histogram", "boxplot"], visible=True),
            gr.update(visible=False),
            gr.update(visible=False)
        )
    elif chart_type == "Category":
        return (
            gr.update(label="Category Column", choices=categorical_cols, visible=True),
            gr.update(label="Value Column (optional)", choices=numeric_cols, visible=True),
            gr.update(label="Plot Type", choices=["bar", "pie"], visible=True),
            gr.update(visible=True, value="sum")
        )
    elif chart_type == "Scatter":
        return (
            gr.update(label="X Column", choices=numeric_cols, visible=True),
            gr.update(label="Y Column", choices=numeric_cols, visible=True),
            gr.update(label="Color By (optional)", choices=categorical_cols, visible=True),
            gr.update(visible=False)
        )
    else:
        return gr.update(), gr.update(), gr.update(), gr.update()


def export_plot(fig):
    """Export plot to PNG"""
    if fig is None:
        return None, "No plot to export"

    try:
        output_path = "exported_plot.png"
        fig.savefig(output_path, dpi=300, bbox_inches='tight')
        return output_path, f"Plot exported to {output_path}"
    except Exception as e:
        return None, f"Error exporting plot: {str(e)}"


def export_data():
    """Export filtered data to CSV"""
    if data_processor.df is None:
        return None, "No data to export"

    try:
        output_path = "exported_data.csv"
        data_processor.export_to_csv(output_path)
        return output_path, f"Data exported to {output_path} ({len(data_processor.df):,} rows)"
    except Exception as e:
        return None, f"Error exporting data: {str(e)}"


def generate_insights():
    """Generate automated insights"""
    if data_processor.df is None:
        return "Please load data first"

    insights_gen = InsightsGenerator(data_processor.df)
    report = insights_gen.format_insights_report()

    return report


def process_nl_query(query, use_llm, model_name):
    """Process natural language query"""
    if data_processor.df is None:
        return "Please load data first", None, None

    if not query or query.strip() == "":
        return "Please enter a query", None, None

    try:
        # Choose interpreter based on user selection
        if use_llm:
            # LLM-based approach
            interpreter = NL2PandasLLM(data_processor.df, model_name=model_name)

            # Check connection first
            conn_success, conn_msg = interpreter.test_connection()
            if not conn_success:
                return f"❌ LLM Connection Error: {conn_msg}\n\nPlease ensure:\n1. Ollama is running: ollama serve\n2. Model is available: ollama pull {model_name}", None, None

            code, description, plot_type, raw_output = interpreter.parse_query(query)
            approach = f"🤖 LLM ({model_name})"
        else:
            # Rule-based approach
            interpreter = NL2PandasInterpreter(data_processor.df)
            code, description, plot_type = interpreter.parse_query(query)
            approach = "🔧 Rule-Based"

        # Execute code
        sandbox = SecureSandbox(data_processor.df)
        success, result, error = sandbox.execute(code)

        if not success:
            return f"**Approach:** {approach}\n\n❌ **Execution Error:** {error}\n\n**Generated Code:**\n```python\n{code}\n```", None, None

        # Format result
        result_text = f"**Approach:** {approach}\n\n**Query:** {query}\n\n**Interpretation:** {description}\n\n"

        if isinstance(result, pd.DataFrame):
            result_text += f"**Result:**\n{result.to_string()}"
            result_df = result
        elif isinstance(result, pd.Series):
            result_text += f"**Result:**\n{result.to_string()}"
            result_df = result.to_frame()
        else:
            result_text += f"**Result:** {result}"
            result_df = None

        result_text += f"\n\n**Generated Code:**\n```python\n{code}\n```"

        # Create plot if applicable
        fig = None
        if plot_type == "bar" and isinstance(result, (pd.Series, pd.DataFrame)):
            fig, ax = plt.subplots(figsize=(10, 6))
            if isinstance(result, pd.Series):
                result.plot(kind='bar', ax=ax, color='steelblue')
            ax.set_title(description)
            plt.xticks(rotation=45, ha='right')
            plt.tight_layout()

        return result_text, result_df, fig

    except Exception as e:
        return f"Error processing query: {str(e)}", None, None


def get_nl_suggestions():
    """Get example queries"""
    if data_processor.df is None:
        return "Please load data first to see suggestions"

    interpreter = NL2PandasInterpreter(data_processor.df)
    suggestions = interpreter.get_suggestions()

    return "**Try these example queries:**\n\n" + "\n".join([f"- {s}" for s in suggestions])


# Build Gradio interface
with gr.Blocks(title="Smart BI Dashboard") as app:
    gr.Markdown("# 📊 Smart BI Dashboard with LLM-Powered Analytics")
    gr.Markdown("Upload your data and explore with automated insights and natural language queries")

    with gr.Tab("📁 Data Upload"):
        with gr.Row():
            file_input = gr.File(label="Upload CSV or Excel File")
        with gr.Row():
            upload_btn = gr.Button("Load Data", variant="primary")

        upload_status = gr.Textbox(label="Status", lines=2)
        dataset_info = gr.Markdown()
        preview_table = gr.Dataframe(label="Data Preview")

        upload_btn.click(
            load_data,
            inputs=[file_input],
            outputs=[upload_status, dataset_info, preview_table]
        )

    with gr.Tab("📊 Summary Statistics"):
        gr.Markdown("### Automated Data Profiling")

        with gr.Row():
            refresh_stats_btn = gr.Button("Generate Statistics", variant="primary")
            corr_btn = gr.Button("Show Correlation Matrix")

        stats_status = gr.Textbox(label="Status", lines=1)

        with gr.Row():
            with gr.Column():
                numeric_stats = gr.Dataframe(label="📊 Numeric Columns Statistics", wrap=True)
            with gr.Column():
                categorical_stats = gr.Dataframe(label="🏷️ Categorical Columns Summary", wrap=True)

        with gr.Row():
            missing_values = gr.Dataframe(label="⚠️ Missing Values (Columns with Issues Only)", wrap=True)

        with gr.Row():
            corr_plot = gr.Plot(label="🔥 Correlation Heatmap")

        corr_status = gr.Textbox(label="Correlation Status", lines=1)

        refresh_stats_btn.click(
            get_summary_stats,
            outputs=[numeric_stats, categorical_stats, missing_values, stats_status]
        )

        corr_btn.click(
            get_correlation,
            outputs=[corr_plot, corr_status]
        )

    with gr.Tab("🔍 Interactive Filtering"):
        gr.Markdown("### Filter Data by Columns")

        with gr.Row():
            with gr.Column():
                gr.Markdown("**Numeric Filters**")
                numeric_filter_col = gr.Dropdown(label="Select Numeric Column", choices=[])
                numeric_min = gr.Number(label="Minimum Value", value=0)
                numeric_max = gr.Number(label="Maximum Value", value=1000000)
                apply_numeric_btn = gr.Button("Apply Numeric Filter")

            with gr.Column():
                gr.Markdown("**Categorical Filters**")
                categorical_filter_col = gr.Dropdown(label="Select Categorical Column", choices=[])
                categorical_values = gr.Dropdown(label="Select Values", choices=[], multiselect=True)
                apply_categorical_btn = gr.Button("Apply Categorical Filter")

        with gr.Row():
            reset_btn = gr.Button("Reset All Filters", variant="secondary")

        filter_status = gr.Textbox(label="Filter Status")
        filtered_preview = gr.Dataframe(label="Filtered Data Preview")

        # Update categorical values when column is selected
        categorical_filter_col.change(
            get_categorical_values,
            inputs=[categorical_filter_col],
            outputs=[categorical_values]
        )

        apply_numeric_btn.click(
            apply_numeric_filter,
            inputs=[numeric_filter_col, numeric_min, numeric_max],
            outputs=[filter_status, filtered_preview]
        )

        apply_categorical_btn.click(
            apply_categorical_filter,
            inputs=[categorical_filter_col, categorical_values],
            outputs=[filter_status, filtered_preview]
        )

        reset_btn.click(
            reset_all_filters,
            outputs=[filter_status, filtered_preview]
        )

        # Update filter dropdowns when data is loaded
        upload_btn.click(
            update_filter_ui,
            outputs=[numeric_filter_col, categorical_filter_col, gr.Dropdown()]
        )

    with gr.Tab("📈 Visualizations"):
        gr.Markdown("### Create Interactive Charts")

        with gr.Row():
            chart_type = gr.Radio(
                choices=["Time Series", "Distribution", "Category", "Scatter"],
                label="Chart Type",
                value="Time Series"
            )

        with gr.Row():
            param1 = gr.Dropdown(label="Parameter 1", choices=[])
            param2 = gr.Dropdown(label="Parameter 2", choices=[])
            param3 = gr.Dropdown(label="Parameter 3", choices=[])
            aggregation = gr.Dropdown(
                label="Aggregation Method",
                choices=["sum", "mean", "count", "median"],
                value="sum",
                visible=True
            )

        with gr.Row():
            create_viz_btn = gr.Button("Create Visualization", variant="primary")
            export_plot_btn = gr.Button("Export Plot as PNG")

        viz_plot = gr.Plot(label="Visualization")
        viz_status = gr.Textbox(label="Status")
        plot_file = gr.File(label="Exported Plot")

        # Update parameters when chart type changes
        chart_type.change(
            update_viz_params,
            inputs=[chart_type],
            outputs=[param1, param2, param3, aggregation]
        )

        # Update parameters when data is loaded
        upload_btn.click(
            lambda: update_viz_params("Time Series"),
            outputs=[param1, param2, param3, aggregation]
        )

        create_viz_btn.click(
            create_visualization,
            inputs=[chart_type, param1, param2, param3, aggregation],
            outputs=[viz_plot, viz_status]
        )

        export_plot_btn.click(
            export_plot,
            inputs=[viz_plot],
            outputs=[plot_file, viz_status]
        )

    with gr.Tab("💡 Insights"):
        gr.Markdown("### Automated Insights Generation")

        generate_insights_btn = gr.Button("Generate Insights", variant="primary")
        insights_output = gr.Textbox(label="Insights Report", lines=30)

        generate_insights_btn.click(
            generate_insights,
            outputs=[insights_output]
        )

    with gr.Tab("🤖 Natural Language Analysis"):
        gr.Markdown("### Ask Questions in Plain English")
        gr.Markdown("Use natural language to query your data without writing code!")

        with gr.Row():
            with gr.Column(scale=3):
                nl_query = gr.Textbox(
                    label="Enter your question",
                    placeholder="e.g., Show me top 10 products by sales",
                    lines=2
                )
            with gr.Column(scale=1):
                use_llm = gr.Checkbox(
                    label="🤖 Use LLM (instead of rule-based)",
                    value=False,
                    info="Requires Ollama running"
                )
                model_name = gr.Dropdown(
                    label="LLM Model",
                    choices=["qwen3:0.6b", "qwen3:1.7b", "qwen2.5:1.5b", "qwen2.5:3b", "qwen2.5:7b", "qwen2.5:8b"],
                    value="qwen3:0.6b",
                    visible=False,
                    info="Pull model: ollama pull <model>"
                )

        with gr.Row():
            nl_submit_btn = gr.Button("Analyze", variant="primary")
            nl_suggestions_btn = gr.Button("Show Examples")

        # Show/hide model selector based on LLM checkbox
        use_llm.change(
            lambda x: gr.update(visible=x),
            inputs=[use_llm],
            outputs=[model_name]
        )

        nl_result = gr.Textbox(label="Analysis Result", lines=15)
        nl_result_table = gr.Dataframe(label="Result Data")
        nl_plot = gr.Plot(label="Visualization")
        nl_suggestions = gr.Markdown()

        nl_submit_btn.click(
            process_nl_query,
            inputs=[nl_query, use_llm, model_name],
            outputs=[nl_result, nl_result_table, nl_plot]
        )

        nl_suggestions_btn.click(
            get_nl_suggestions,
            outputs=[nl_suggestions]
        )

    with gr.Tab("💾 Export"):
        gr.Markdown("### Export Filtered Data and Visualizations")

        export_data_btn = gr.Button("Export Current Data to CSV", variant="primary")
        export_file = gr.File(label="Exported File")
        export_status = gr.Textbox(label="Export Status")

        export_data_btn.click(
            export_data,
            outputs=[export_file, export_status]
        )

    gr.Markdown("---")
    gr.Markdown("Built with Gradio + Pandas + Strategy Pattern | Features: Data Upload, Statistics, Filtering, Visualizations, Insights, NL Analysis")


if __name__ == "__main__":
    app.launch(share=False)
