"""
Natural Language to Pandas Code Interpreter
Converts user queries into executable pandas code
"""
import re
import pandas as pd


class NL2PandasInterpreter:
    """Converts natural language queries to pandas code"""

    def __init__(self, df):
        """
        Initialize interpreter with DataFrame metadata.

        Args:
            df: pandas DataFrame to analyze
        """
        self.df = df
        self.columns = list(df.columns)
        self.numeric_columns = list(df.select_dtypes(include=['number']).columns)
        self.categorical_columns = list(df.select_dtypes(include=['object', 'category']).columns)
        self.date_columns = list(df.select_dtypes(include=['datetime64']).columns)

    def parse_query(self, query):
        """
        Parse natural language query and generate pandas code.

        Args:
            query: Natural language query string

        Returns:
            tuple: (code: str, description: str, plot_type: str or None)
        """
        query_lower = query.lower().strip()

        # Detect intent and generate appropriate code
        if self._is_top_query(query_lower):
            return self._generate_top_code(query_lower)
        elif self._is_bottom_query(query_lower):
            return self._generate_bottom_code(query_lower)
        elif self._is_trend_query(query_lower):
            return self._generate_trend_code(query_lower)
        elif self._is_filter_query(query_lower):
            return self._generate_filter_code(query_lower)
        elif self._is_distribution_query(query_lower):
            return self._generate_distribution_code(query_lower)
        elif self._is_count_query(query_lower):
            return self._generate_count_code(query_lower)
        elif self._is_average_query(query_lower):
            return self._generate_average_code(query_lower)
        elif self._is_summary_query(query_lower):
            return self._generate_summary_code(query_lower)
        else:
            return self._generate_generic_code(query_lower)

    def _is_top_query(self, query):
        """Check if query is asking for top performers"""
        return any(word in query for word in ['top', 'highest', 'best', 'maximum', 'largest'])

    def _is_bottom_query(self, query):
        """Check if query is asking for bottom performers"""
        return any(word in query for word in ['bottom', 'lowest', 'worst', 'minimum', 'smallest'])

    def _is_trend_query(self, query):
        """Check if query is asking for trends"""
        return any(word in query for word in ['trend', 'over time', 'monthly', 'yearly', 'time series'])

    def _is_filter_query(self, query):
        """Check if query is filtering data"""
        return any(word in query for word in ['filter', 'where', 'only', 'show me', 'get'])

    def _is_distribution_query(self, query):
        """Check if query is about distribution"""
        return any(word in query for word in ['distribution', 'histogram', 'spread'])

    def _is_count_query(self, query):
        """Check if query is counting"""
        return any(word in query for word in ['count', 'how many', 'number of'])

    def _is_average_query(self, query):
        """Check if query is about averages"""
        return any(word in query for word in ['average', 'mean', 'avg'])

    def _is_summary_query(self, query):
        """Check if query is asking for summary statistics"""
        return any(word in query for word in ['summary', 'describe', 'statistics', 'stats'])

    def _extract_number(self, query):
        """Extract number from query (e.g., 'top 5' -> 5)"""
        numbers = re.findall(r'\b(\d+)\b', query)
        return int(numbers[0]) if numbers else 5

    def _extract_column(self, query, column_list):
        """Extract column name from query"""
        for col in column_list:
            if col.lower() in query:
                return col
        return None

    def _generate_top_code(self, query):
        """Generate code for top performers query"""
        n = self._extract_number(query)

        # Find relevant columns
        value_col = self._extract_column(query, self.numeric_columns) or 'Sales'
        group_col = self._extract_column(query, self.categorical_columns)

        if group_col:
            code = f"result = df.groupby('{group_col}')['{value_col}'].sum().sort_values(ascending=False).head({n})"
            description = f"Top {n} {group_col} by {value_col}"
            plot_type = "bar"
        else:
            code = f"result = df.nlargest({n}, '{value_col}')['{value_col}']"
            description = f"Top {n} records by {value_col}"
            plot_type = None

        return code, description, plot_type

    def _generate_bottom_code(self, query):
        """Generate code for bottom performers query"""
        n = self._extract_number(query)

        value_col = self._extract_column(query, self.numeric_columns) or 'Sales'
        group_col = self._extract_column(query, self.categorical_columns)

        if group_col:
            code = f"result = df.groupby('{group_col}')['{value_col}'].sum().sort_values().head({n})"
            description = f"Bottom {n} {group_col} by {value_col}"
            plot_type = "bar"
        else:
            code = f"result = df.nsmallest({n}, '{value_col}')['{value_col}']"
            description = f"Bottom {n} records by {value_col}"
            plot_type = None

        return code, description, plot_type

    def _generate_trend_code(self, query):
        """Generate code for trend analysis"""
        date_col = self._extract_column(query, self.date_columns) or (self.date_columns[0] if self.date_columns else None)
        value_col = self._extract_column(query, self.numeric_columns) or 'Sales'

        if date_col:
            code = f"""
result = df.groupby(df['{date_col}'].dt.to_period('M'))['{value_col}'].sum()
result.index = result.index.astype(str)
""".strip()
            description = f"{value_col} trend over time"
            plot_type = "line"
        else:
            code = "result = 'No date column found in dataset'"
            description = "Trend analysis requires a date column"
            plot_type = None

        return code, description, plot_type

    def _generate_filter_code(self, query):
        """Generate code for filtering data"""
        # Try to extract filter conditions
        code = "result = df.head(10)"
        description = "Filtered data (showing first 10 rows)"

        # Look for specific values mentioned
        for col in self.categorical_columns:
            if col.lower() in query:
                # Try to find unique values
                unique_values = self.df[col].unique()
                for val in unique_values:
                    if str(val).lower() in query:
                        code = f"result = df[df['{col}'] == '{val}']"
                        description = f"Records where {col} = {val}"
                        break

        return code, description, None

    def _generate_distribution_code(self, query):
        """Generate code for distribution analysis"""
        value_col = self._extract_column(query, self.numeric_columns) or 'Sales'

        code = f"result = df['{value_col}'].describe()"
        description = f"Distribution of {value_col}"
        plot_type = "histogram"

        return code, description, plot_type

    def _generate_count_code(self, query):
        """Generate code for counting"""
        group_col = self._extract_column(query, self.categorical_columns)

        if group_col:
            code = f"result = df['{group_col}'].value_counts()"
            description = f"Count by {group_col}"
            plot_type = "bar"
        else:
            code = "result = len(df)"
            description = "Total record count"
            plot_type = None

        return code, description, plot_type

    def _generate_average_code(self, query):
        """Generate code for average calculations"""
        value_col = self._extract_column(query, self.numeric_columns) or 'Sales'
        group_col = self._extract_column(query, self.categorical_columns)

        if group_col:
            code = f"result = df.groupby('{group_col}')['{value_col}'].mean().sort_values(ascending=False)"
            description = f"Average {value_col} by {group_col}"
            plot_type = "bar"
        else:
            code = f"result = df['{value_col}'].mean()"
            description = f"Average {value_col}"
            plot_type = None

        return code, description, plot_type

    def _generate_summary_code(self, query):
        """Generate code for summary statistics"""
        value_col = self._extract_column(query, self.numeric_columns)

        if value_col:
            code = f"result = df['{value_col}'].describe()"
            description = f"Summary statistics for {value_col}"
        else:
            code = "result = df.describe()"
            description = "Summary statistics for all numeric columns"

        return code, description, None

    def _generate_generic_code(self, query):
        """Generate generic code for unrecognized queries"""
        code = "result = df.head(10)"
        description = "Showing first 10 rows (query not fully understood)"

        return code, description, None

    def get_suggestions(self):
        """Get example queries that users can try"""
        suggestions = []

        if self.numeric_columns:
            value_col = self.numeric_columns[0]
            suggestions.append(f"Show me top 10 by {value_col}")
            suggestions.append(f"What is the average {value_col}?")

        if self.categorical_columns:
            cat_col = self.categorical_columns[0]
            suggestions.append(f"Count by {cat_col}")

        if self.date_columns and self.numeric_columns:
            suggestions.append(f"Show trend over time")

        suggestions.extend([
            "Show me the distribution of sales",
            "What are the bottom 5 performers?",
            "Give me a summary of the data"
        ])

        return suggestions


def test_interpreter():
    """Test the interpreter with sample queries"""
    # Create sample data
    df = pd.DataFrame({
        'Order Date': pd.date_range('2020-01-01', periods=100),
        'Category': ['A', 'B', 'C'] * 33 + ['A'],
        'Sales': range(100, 200),
        'Region': ['East', 'West', 'North', 'South'] * 25
    })

    interpreter = NL2PandasInterpreter(df)

    # Test queries
    queries = [
        "Show me top 5 by sales",
        "What is the average sales by category?",
        "Show trend over time",
        "Count by region",
        "Show me the distribution of sales"
    ]

    for query in queries:
        print(f"\nQuery: {query}")
        code, description, plot_type = interpreter.parse_query(query)
        print(f"Description: {description}")
        print(f"Code:\n{code}")
        print(f"Plot type: {plot_type}")


if __name__ == "__main__":
    test_interpreter()
