"""
Data processing module for loading, profiling, and filtering data
"""
import pandas as pd
import numpy as np
from utils import safe_convert_datetime, detect_column_types


class DataProcessor:
    """Handles data loading, validation, profiling, and filtering"""

    def __init__(self):
        self.df = None
        self.original_df = None
        self.column_types = None

    def load_data(self, file_path):
        """
        Load data from CSV or Excel file.

        Args:
            file_path: Path to the data file

        Returns:
            tuple: (success: bool, message: str, info: dict)
        """
        try:
            # Determine file type and load accordingly
            if file_path.endswith('.csv'):
                self.df = pd.read_csv(file_path)
            elif file_path.endswith(('.xlsx', '.xls')):
                self.df = pd.read_excel(file_path)
            else:
                return False, "Invalid file format. Please upload CSV or Excel file.", {}

            # Store original for reset
            self.original_df = self.df.copy()

            # Auto-detect and convert date columns
            self._auto_detect_dates()

            # Detect column types
            self.column_types = detect_column_types(self.df)

            # Prepare dataset info
            info = {
                'shape': self.df.shape,
                'columns': list(self.df.columns),
                'dtypes': self.df.dtypes.astype(str).to_dict(),
                'memory_usage': f"{self.df.memory_usage(deep=True).sum() / 1024**2:.2f} MB"
            }

            return True, f"Successfully loaded {self.df.shape[0]} rows and {self.df.shape[1]} columns", info

        except Exception as e:
            return False, f"Error reading file: {str(e)}", {}

    def _auto_detect_dates(self):
        """Automatically detect and convert date columns"""
        for col in self.df.columns:
            if 'date' in col.lower() or 'time' in col.lower():
                converted = safe_convert_datetime(self.df[col])
                if converted.dtype == 'datetime64[ns]':
                    self.df[col] = converted

    def get_preview(self, n_rows=10, head=True):
        """
        Get preview of the dataset.

        Args:
            n_rows: Number of rows to show
            head: If True, show first n rows; otherwise show last n rows

        Returns:
            pandas DataFrame
        """
        if self.df is None:
            return None
        return self.df.head(n_rows) if head else self.df.tail(n_rows)

    def get_summary_statistics(self):
        """
        Generate comprehensive summary statistics.

        Returns:
            dict: Summary statistics for numeric and categorical columns
        """
        if self.df is None:
            return {}

        summary = {
            'numeric': {},
            'categorical': {},
            'missing_values': {},
            'correlation': None
        }

        # Numeric statistics
        numeric_cols = self.df.select_dtypes(include=[np.number]).columns
        for col in numeric_cols:
            summary['numeric'][col] = {
                'count': self.df[col].count(),
                'mean': self.df[col].mean(),
                'median': self.df[col].median(),
                'std': self.df[col].std(),
                'min': self.df[col].min(),
                'max': self.df[col].max(),
                'q25': self.df[col].quantile(0.25),
                'q50': self.df[col].quantile(0.50),
                'q75': self.df[col].quantile(0.75)
            }

        # Categorical statistics
        categorical_cols = self.df.select_dtypes(include=['object', 'category']).columns
        for col in categorical_cols:
            value_counts = self.df[col].value_counts()
            summary['categorical'][col] = {
                'unique_count': self.df[col].nunique(),
                'mode': self.df[col].mode()[0] if len(self.df[col].mode()) > 0 else None,
                'top_5_values': value_counts.head(5).to_dict()
            }

        # Missing values
        missing = self.df.isna().sum()
        missing_pct = (missing / len(self.df)) * 100
        summary['missing_values'] = pd.DataFrame({
            'Missing Count': missing,
            'Percentage': missing_pct
        }).to_dict('index')

        # Correlation matrix (numeric columns only)
        if len(numeric_cols) > 1:
            summary['correlation'] = self.df[numeric_cols].corr()

        return summary

    def apply_filters(self, filters):
        """
        Apply filters to the dataset.

        Args:
            filters: Dictionary of filter conditions
                {
                    'numeric': {col: (min, max)},
                    'categorical': {col: [values]},
                    'datetime': {col: (start_date, end_date)}
                }

        Returns:
            pandas DataFrame: Filtered dataset
        """
        if self.df is None:
            return None

        # Start with original data
        filtered_df = self.original_df.copy()

        # Apply numeric filters
        if 'numeric' in filters:
            for col, (min_val, max_val) in filters['numeric'].items():
                if col in filtered_df.columns:
                    filtered_df = filtered_df[
                        (filtered_df[col] >= min_val) &
                        (filtered_df[col] <= max_val)
                    ]

        # Apply categorical filters
        if 'categorical' in filters:
            for col, values in filters['categorical'].items():
                if col in filtered_df.columns and values:
                    filtered_df = filtered_df[filtered_df[col].isin(values)]

        # Apply datetime filters
        if 'datetime' in filters:
            for col, (start_date, end_date) in filters['datetime'].items():
                if col in filtered_df.columns:
                    filtered_df = filtered_df[
                        (filtered_df[col] >= pd.to_datetime(start_date)) &
                        (filtered_df[col] <= pd.to_datetime(end_date))
                    ]

        self.df = filtered_df
        return filtered_df

    def reset_filters(self):
        """Reset to original dataset"""
        if self.original_df is not None:
            self.df = self.original_df.copy()
        return self.df

    def export_to_csv(self, file_path):
        """Export current dataset to CSV"""
        if self.df is not None:
            self.df.to_csv(file_path, index=False)
            return True
        return False
