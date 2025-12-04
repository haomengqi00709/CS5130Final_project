"""
Utility functions for the BI Dashboard
"""
import pandas as pd
import numpy as np


def detect_column_types(df):
    """
    Automatically detect column types for filtering UI generation.

    Returns:
        dict: Column names grouped by type (numeric, categorical, datetime)
    """
    numeric_cols = []
    categorical_cols = []
    datetime_cols = []

    for col in df.columns:
        if pd.api.types.is_numeric_dtype(df[col]):
            # Check if it's likely a numeric column (not ID)
            if df[col].nunique() > 10:  # More than 10 unique values
                numeric_cols.append(col)
            else:
                categorical_cols.append(col)
        elif pd.api.types.is_datetime64_any_dtype(df[col]):
            datetime_cols.append(col)
        else:
            categorical_cols.append(col)

    return {
        'numeric': numeric_cols,
        'categorical': categorical_cols,
        'datetime': datetime_cols
    }


def format_number(num):
    """Format numbers for display"""
    if pd.isna(num):
        return "N/A"
    if abs(num) >= 1000000:
        return f"${num/1000000:.2f}M"
    elif abs(num) >= 1000:
        return f"${num/1000:.2f}K"
    else:
        return f"${num:.2f}"


def safe_convert_datetime(series):
    """
    Safely convert a series to datetime, trying multiple formats.

    Args:
        series: pandas Series to convert

    Returns:
        pandas Series with datetime dtype or original series if conversion fails
    """
    try:
        # Try automatic parsing first
        return pd.to_datetime(series, errors='coerce')
    except Exception:
        # Try common date formats
        for fmt in ['%d/%m/%Y', '%m/%d/%Y', '%Y-%m-%d', '%d-%m-%Y']:
            try:
                return pd.to_datetime(series, format=fmt, errors='coerce')
            except Exception:
                continue
        # Return original if all conversions fail
        return series


def get_column_summary(df, column):
    """
    Get a summary of a specific column.

    Args:
        df: DataFrame
        column: Column name

    Returns:
        dict: Summary statistics for the column
    """
    summary = {
        'name': column,
        'dtype': str(df[column].dtype),
        'non_null_count': df[column].count(),
        'null_count': df[column].isna().sum(),
        'null_percentage': (df[column].isna().sum() / len(df)) * 100
    }

    if pd.api.types.is_numeric_dtype(df[column]):
        summary.update({
            'mean': df[column].mean(),
            'median': df[column].median(),
            'std': df[column].std(),
            'min': df[column].min(),
            'max': df[column].max(),
            'q25': df[column].quantile(0.25),
            'q75': df[column].quantile(0.75)
        })
    else:
        summary.update({
            'unique_count': df[column].nunique(),
            'mode': df[column].mode()[0] if len(df[column].mode()) > 0 else None,
            'top_values': df[column].value_counts().head(5).to_dict()
        })

    return summary
