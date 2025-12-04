"""
Visualization module using Strategy Pattern for chart rendering
"""
from abc import ABC, abstractmethod
import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd
import numpy as np


class VisualizationStrategy(ABC):
    """Abstract base class for visualization strategies"""

    @abstractmethod
    def create_plot(self, df, **kwargs):
        """
        Create a plot based on the strategy.

        Args:
            df: DataFrame to visualize
            **kwargs: Additional parameters for the plot

        Returns:
            matplotlib Figure object
        """
        pass


class TimeSeriesPlotStrategy(VisualizationStrategy):
    """Strategy for creating time series plots"""

    def create_plot(self, df, date_col, value_col, aggregation='sum', title=None):
        """
        Create a time series plot.

        Args:
            df: DataFrame
            date_col: Column name for date/time
            value_col: Column name for values
            aggregation: Aggregation method (sum, mean, count, median)
            title: Plot title

        Returns:
            matplotlib Figure
        """
        fig, ax = plt.subplots(figsize=(12, 6))

        # Ensure date column is datetime
        df_plot = df.copy()
        df_plot[date_col] = pd.to_datetime(df_plot[date_col])

        # Group by date and aggregate
        if aggregation == 'sum':
            grouped = df_plot.groupby(df_plot[date_col].dt.to_period('M'))[value_col].sum()
        elif aggregation == 'mean':
            grouped = df_plot.groupby(df_plot[date_col].dt.to_period('M'))[value_col].mean()
        elif aggregation == 'count':
            grouped = df_plot.groupby(df_plot[date_col].dt.to_period('M'))[value_col].count()
        elif aggregation == 'median':
            grouped = df_plot.groupby(df_plot[date_col].dt.to_period('M'))[value_col].median()
        else:
            grouped = df_plot.groupby(df_plot[date_col].dt.to_period('M'))[value_col].sum()

        # Convert period to timestamp for plotting
        grouped.index = grouped.index.to_timestamp()

        # Plot
        ax.plot(grouped.index, grouped.values, marker='o', linewidth=2, markersize=6)
        ax.set_xlabel('Date', fontsize=12)
        ax.set_ylabel(f'{value_col} ({aggregation})', fontsize=12)
        ax.set_title(title or f'{value_col} Over Time ({aggregation.capitalize()})', fontsize=14)
        ax.grid(True, alpha=0.3)
        plt.xticks(rotation=45, ha='right')
        plt.tight_layout()

        return fig


class DistributionPlotStrategy(VisualizationStrategy):
    """Strategy for creating distribution plots (histogram/boxplot)"""

    def create_plot(self, df, column, plot_type='histogram', title=None):
        """
        Create a distribution plot.

        Args:
            df: DataFrame
            column: Column name to visualize
            plot_type: 'histogram' or 'boxplot'
            title: Plot title

        Returns:
            matplotlib Figure
        """
        fig, ax = plt.subplots(figsize=(10, 6))

        if plot_type == 'histogram':
            ax.hist(df[column].dropna(), bins=30, color='skyblue', edgecolor='black', alpha=0.7)
            ax.set_xlabel(column, fontsize=12)
            ax.set_ylabel('Frequency', fontsize=12)
            ax.set_title(title or f'Distribution of {column}', fontsize=14)
            ax.grid(True, alpha=0.3, axis='y')
        else:  # boxplot
            ax.boxplot(df[column].dropna(), vert=True, patch_artist=True,
                      boxprops=dict(facecolor='lightblue', alpha=0.7))
            ax.set_ylabel(column, fontsize=12)
            ax.set_title(title or f'Box Plot of {column}', fontsize=14)
            ax.grid(True, alpha=0.3, axis='y')

        plt.tight_layout()
        return fig


class CategoryPlotStrategy(VisualizationStrategy):
    """Strategy for creating category plots (bar/pie)"""

    def create_plot(self, df, category_col, value_col=None, plot_type='bar',
                   aggregation='sum', top_n=10, title=None):
        """
        Create a category plot.

        Args:
            df: DataFrame
            category_col: Column name for categories
            value_col: Column name for values (optional for count)
            plot_type: 'bar' or 'pie'
            aggregation: Aggregation method (sum, mean, count, median)
            top_n: Number of top categories to show
            title: Plot title

        Returns:
            matplotlib Figure
        """
        fig, ax = plt.subplots(figsize=(12, 6))

        # Aggregate data
        if value_col is None or aggregation == 'count':
            data = df[category_col].value_counts().head(top_n)
            ylabel = 'Count'
        else:
            if aggregation == 'sum':
                data = df.groupby(category_col)[value_col].sum().sort_values(ascending=False).head(top_n)
            elif aggregation == 'mean':
                data = df.groupby(category_col)[value_col].mean().sort_values(ascending=False).head(top_n)
            elif aggregation == 'median':
                data = df.groupby(category_col)[value_col].median().sort_values(ascending=False).head(top_n)
            else:
                data = df.groupby(category_col)[value_col].sum().sort_values(ascending=False).head(top_n)
            ylabel = f'{value_col} ({aggregation})'

        if plot_type == 'bar':
            bars = ax.bar(range(len(data)), data.values, color='steelblue', alpha=0.7)
            ax.set_xticks(range(len(data)))
            ax.set_xticklabels(data.index, rotation=45, ha='right')
            ax.set_xlabel(category_col, fontsize=12)
            ax.set_ylabel(ylabel, fontsize=12)
            ax.set_title(title or f'{ylabel} by {category_col}', fontsize=14)
            ax.grid(True, alpha=0.3, axis='y')

            # Add value labels on bars
            for bar in bars:
                height = bar.get_height()
                ax.text(bar.get_x() + bar.get_width()/2., height,
                       f'{height:.0f}',
                       ha='center', va='bottom', fontsize=9)
        else:  # pie chart
            ax.pie(data.values, labels=data.index, autopct='%1.1f%%',
                  startangle=90, colors=plt.cm.Set3(range(len(data))))
            ax.set_title(title or f'{ylabel} by {category_col}', fontsize=14)

        plt.tight_layout()
        return fig


class ScatterPlotStrategy(VisualizationStrategy):
    """Strategy for creating scatter plots"""

    def create_plot(self, df, x_col, y_col, color_col=None, title=None):
        """
        Create a scatter plot.

        Args:
            df: DataFrame
            x_col: Column name for x-axis
            y_col: Column name for y-axis
            color_col: Optional column for color coding
            title: Plot title

        Returns:
            matplotlib Figure
        """
        fig, ax = plt.subplots(figsize=(10, 6))

        if color_col and color_col in df.columns:
            # Color by category
            categories = df[color_col].unique()
            colors = plt.cm.Set3(np.linspace(0, 1, len(categories)))

            for i, category in enumerate(categories):
                mask = df[color_col] == category
                ax.scatter(df[mask][x_col], df[mask][y_col],
                          label=category, alpha=0.6, s=50, color=colors[i])
            ax.legend(bbox_to_anchor=(1.05, 1), loc='upper left')
        else:
            ax.scatter(df[x_col], df[y_col], alpha=0.6, s=50, color='steelblue')

        ax.set_xlabel(x_col, fontsize=12)
        ax.set_ylabel(y_col, fontsize=12)
        ax.set_title(title or f'{y_col} vs {x_col}', fontsize=14)
        ax.grid(True, alpha=0.3)
        plt.tight_layout()

        return fig


class HeatmapStrategy(VisualizationStrategy):
    """Strategy for creating correlation heatmaps"""

    def create_plot(self, df, columns=None, title=None):
        """
        Create a correlation heatmap.

        Args:
            df: DataFrame
            columns: List of columns to include (defaults to all numeric)
            title: Plot title

        Returns:
            matplotlib Figure
        """
        fig, ax = plt.subplots(figsize=(10, 8))

        # Select numeric columns
        if columns:
            numeric_df = df[columns].select_dtypes(include=[np.number])
        else:
            numeric_df = df.select_dtypes(include=[np.number])

        # Calculate correlation
        corr = numeric_df.corr()

        # Create heatmap
        sns.heatmap(corr, annot=True, fmt='.2f', cmap='coolwarm',
                   center=0, square=True, linewidths=1,
                   cbar_kws={"shrink": 0.8}, ax=ax)

        ax.set_title(title or 'Correlation Heatmap', fontsize=14)
        plt.tight_layout()

        return fig


class VisualizationContext:
    """Context class that uses a visualization strategy"""

    def __init__(self):
        self.strategy = None
        self.strategies = {
            'time_series': TimeSeriesPlotStrategy(),
            'distribution': DistributionPlotStrategy(),
            'category': CategoryPlotStrategy(),
            'scatter': ScatterPlotStrategy(),
            'heatmap': HeatmapStrategy()
        }

    def set_strategy(self, strategy_name):
        """Set the visualization strategy"""
        if strategy_name in self.strategies:
            self.strategy = self.strategies[strategy_name]
        else:
            raise ValueError(f"Unknown strategy: {strategy_name}")

    def create_visualization(self, df, **kwargs):
        """Create visualization using the current strategy"""
        if self.strategy is None:
            raise ValueError("No strategy set")
        return self.strategy.create_plot(df, **kwargs)
