"""
Automated insights generation module - FULLY DATASET AGNOSTIC
Works with any dataset by auto-detecting column types and structure
"""
import pandas as pd
import numpy as np
from datetime import datetime


class InsightsGenerator:
    """Generate automated insights from data"""

    def __init__(self, df):
        self.df = df
        self._auto_detect_columns()

    def _auto_detect_columns(self):
        """Auto-detect key columns for analysis"""
        # Numeric columns
        numeric_cols = self.df.select_dtypes(include=[np.number]).columns.tolist()

        # Find the "main value column" - typically has largest range/variance
        self.main_value_col = None
        if numeric_cols:
            # Prefer columns with "sales", "revenue", "amount", "price" in name
            priority_keywords = ['sales', 'revenue', 'amount', 'price', 'total', 'value']
            for keyword in priority_keywords:
                matching = [col for col in numeric_cols if keyword in col.lower()]
                if matching:
                    self.main_value_col = matching[0]
                    break

            # Otherwise, use column with largest range
            if self.main_value_col is None and numeric_cols:
                ranges = {col: self.df[col].max() - self.df[col].min() for col in numeric_cols}
                self.main_value_col = max(ranges, key=ranges.get)

        # Categorical columns (exclude high cardinality like IDs)
        categorical_cols = self.df.select_dtypes(include=['object', 'category']).columns.tolist()
        self.grouping_cols = []
        for col in categorical_cols:
            unique_ratio = self.df[col].nunique() / len(self.df)
            # Good grouping column: 2-50 unique values and <30% cardinality
            if 2 <= self.df[col].nunique() <= 50 and unique_ratio < 0.3:
                self.grouping_cols.append(col)

        # Date columns
        self.date_cols = self.df.select_dtypes(include=['datetime64']).columns.tolist()

    def generate_all_insights(self):
        """
        Generate comprehensive insights from the dataset.

        Returns:
            dict: Dictionary of insights by category
        """
        insights = {
            'summary': self._generate_summary(),
            'top_performers': self._find_top_performers(),
            'bottom_performers': self._find_bottom_performers(),
            'trends': self._detect_trends(),
            'anomalies': self._detect_anomalies(),
            'recommendations': self._generate_recommendations()
        }

        return insights

    def _generate_summary(self):
        """Generate executive summary"""
        summary = []

        # Dataset overview
        summary.append(f"Dataset contains {len(self.df):,} records across {len(self.df.columns)} columns.")

        # Main value column summary
        if self.main_value_col:
            total = self.df[self.main_value_col].sum()
            avg = self.df[self.main_value_col].mean()
            summary.append(f"Total {self.main_value_col}: {total:,.2f} with an average of {avg:,.2f} per record.")

        # Date range
        if self.date_cols:
            date_col = self.date_cols[0]
            min_date = self.df[date_col].min()
            max_date = self.df[date_col].max()
            summary.append(f"Data spans from {min_date.strftime('%Y-%m-%d')} to {max_date.strftime('%Y-%m-%d')}.")

        # Grouping columns detected
        if self.grouping_cols:
            summary.append(f"Detected {len(self.grouping_cols)} categorical grouping columns: {', '.join(self.grouping_cols[:3])}.")

        return summary

    def _find_top_performers(self, n=5):
        """Find top performers across different dimensions"""
        top_performers = {}

        if not self.main_value_col:
            return {"Note": "No numeric value column detected for ranking"}

        # Top performers by each grouping column
        for group_col in self.grouping_cols[:3]:  # Limit to top 3 grouping columns
            try:
                top = self.df.groupby(group_col)[self.main_value_col].sum().sort_values(ascending=False).head(n)
                top_performers[f'Top {group_col} by {self.main_value_col}'] = top.to_dict()
            except Exception:
                continue

        # Top individual records
        if self.main_value_col in self.df.columns:
            top_records = self.df.nlargest(n, self.main_value_col)[[self.main_value_col]].copy()

            # Add a descriptive column if available (first text column)
            text_cols = [col for col in self.df.columns if self.df[col].dtype == 'object']
            if text_cols:
                desc_col = text_cols[0]
                top_records[desc_col] = self.df.nlargest(n, self.main_value_col)[desc_col].values

            top_performers[f'Highest {self.main_value_col} Records'] = top_records.to_dict('records')

        return top_performers

    def _find_bottom_performers(self, n=5):
        """Find bottom performers that may need attention"""
        bottom_performers = {}

        if not self.main_value_col:
            return {"Note": "No numeric value column detected for ranking"}

        # Bottom performers by each grouping column
        for group_col in self.grouping_cols[:2]:  # Limit to top 2 grouping columns
            try:
                bottom = self.df.groupby(group_col)[self.main_value_col].sum().sort_values().head(n)
                bottom_performers[f'Bottom {group_col} by {self.main_value_col}'] = bottom.to_dict()
            except Exception:
                continue

        return bottom_performers

    def _detect_trends(self):
        """Detect trends in time-based data"""
        trends = []

        if not self.date_cols or not self.main_value_col:
            return ["No time-series data detected for trend analysis."]

        try:
            date_col = self.date_cols[0]

            # Monthly trend
            monthly_values = self.df.groupby(self.df[date_col].dt.to_period('M'))[self.main_value_col].sum()

            if len(monthly_values) >= 3:
                # Calculate trend direction
                recent = monthly_values.tail(3)
                older = monthly_values.head(3)

                recent_avg = recent.mean()
                older_avg = older.mean()

                if recent_avg > older_avg * 1.1:
                    pct_change = ((recent_avg/older_avg - 1) * 100)
                    trends.append(f"{self.main_value_col} shows an upward trend: Recent 3 months average ({recent_avg:,.2f}) is {pct_change:.1f}% higher than the first 3 months.")
                elif recent_avg < older_avg * 0.9:
                    pct_change = ((1 - recent_avg/older_avg) * 100)
                    trends.append(f"{self.main_value_col} shows a downward trend: Recent 3 months average ({recent_avg:,.2f}) is {pct_change:.1f}% lower than the first 3 months.")
                else:
                    trends.append(f"{self.main_value_col} remains relatively stable over time with recent average of {recent_avg:,.2f}.")

                # Find best and worst periods
                best_period = monthly_values.idxmax()
                worst_period = monthly_values.idxmin()
                trends.append(f"Best period: {best_period} ({monthly_values.max():,.2f})")
                trends.append(f"Worst period: {worst_period} ({monthly_values.min():,.2f})")

        except Exception as e:
            trends.append(f"Trend analysis unavailable: {str(e)}")

        return trends

    def _detect_anomalies(self):
        """Detect anomalies using statistical methods"""
        anomalies = []

        numeric_cols = self.df.select_dtypes(include=[np.number]).columns

        for col in numeric_cols:
            if self.df[col].count() > 0:
                mean = self.df[col].mean()
                std = self.df[col].std()

                if std > 0:
                    # Find outliers (beyond 3 standard deviations)
                    outliers = self.df[(self.df[col] > mean + 3*std) | (self.df[col] < mean - 3*std)]

                    if len(outliers) > 0:
                        anomalies.append(
                            f"{col}: Found {len(outliers)} outliers "
                            f"(beyond 3σ from mean {mean:,.2f})"
                        )

        return anomalies if anomalies else ["No significant anomalies detected."]

    def _generate_recommendations(self):
        """Generate actionable recommendations"""
        recommendations = []

        # Check for missing values
        missing = self.df.isna().sum()
        critical_missing = missing[missing > len(self.df) * 0.1]  # > 10% missing

        if len(critical_missing) > 0:
            recommendations.append(
                f"Data Quality: {len(critical_missing)} columns have >10% missing values. "
                f"Consider imputation or data collection improvements."
            )

        # Check for categorical column diversity
        categorical_cols = self.df.select_dtypes(include=['object', 'category']).columns

        for col in categorical_cols:
            unique_ratio = self.df[col].nunique() / len(self.df)
            if unique_ratio > 0.9:
                recommendations.append(
                    f"{col} has very high cardinality ({self.df[col].nunique()} unique values). "
                    f"Consider grouping or categorization."
                )

        # Value-based recommendations
        if self.main_value_col and self.grouping_cols:
            try:
                group_col = self.grouping_cols[0]
                grouped = self.df.groupby(group_col)[self.main_value_col].sum().sort_values(ascending=False)
                top_group = grouped.index[0]
                recommendations.append(
                    f"Focus on '{top_group}' ({group_col}) - it generates the highest total {self.main_value_col} "
                    f"({grouped.iloc[0]:,.2f})."
                )
            except Exception:
                pass

        if not recommendations:
            recommendations.append("Data quality looks good. Continue monitoring key metrics.")

        return recommendations

    def format_insights_report(self):
        """Generate a formatted text report of all insights"""
        insights = self.generate_all_insights()

        report = []
        report.append("=" * 60)
        report.append("AUTOMATED INSIGHTS REPORT")
        report.append("=" * 60)
        report.append("")

        # Summary
        report.append("📊 EXECUTIVE SUMMARY")
        report.append("-" * 60)
        for item in insights['summary']:
            report.append(f"  • {item}")
        report.append("")

        # Top Performers
        report.append("🏆 TOP PERFORMERS")
        report.append("-" * 60)
        for category, data in insights['top_performers'].items():
            report.append(f"  {category}:")
            if isinstance(data, dict):
                for key, value in list(data.items())[:3]:
                    if isinstance(value, (int, float)):
                        report.append(f"    - {key}: {value:,.2f}")
                    else:
                        report.append(f"    - {key}: {value}")
            elif isinstance(data, str):
                report.append(f"    {data}")
            report.append("")

        # Trends
        report.append("📈 TRENDS")
        report.append("-" * 60)
        for trend in insights['trends']:
            report.append(f"  • {trend}")
        report.append("")

        # Anomalies
        report.append("⚠️  ANOMALIES")
        report.append("-" * 60)
        for anomaly in insights['anomalies']:
            report.append(f"  • {anomaly}")
        report.append("")

        # Recommendations
        report.append("💡 RECOMMENDATIONS")
        report.append("-" * 60)
        for rec in insights['recommendations']:
            report.append(f"  • {rec}")
        report.append("")

        report.append("=" * 60)

        return "\n".join(report)
