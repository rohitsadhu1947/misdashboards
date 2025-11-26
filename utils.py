"""
Utility functions for the InsureTech MIS Dashboard
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import json


def format_indian_currency(amount):
    """
    Format number as Indian currency with proper notation
    
    Args:
        amount: Numeric value
    
    Returns:
        Formatted string (e.g., ₹10.5L, ₹2.3Cr)
    """
    if pd.isna(amount) or amount == 0:
        return "₹0"
    
    amount = float(amount)
    
    if amount >= 10000000:  # 1 Crore
        return f"₹{amount/10000000:.2f}Cr"
    elif amount >= 100000:  # 1 Lakh
        return f"₹{amount/100000:.2f}L"
    elif amount >= 1000:  # 1 Thousand
        return f"₹{amount/1000:.2f}K"
    else:
        return f"₹{amount:.2f}"


def format_percentage(value, decimals=1):
    """Format value as percentage"""
    if pd.isna(value):
        return "0%"
    return f"{value:.{decimals}f}%"


def format_number(value, decimals=0):
    """Format large numbers with commas"""
    if pd.isna(value):
        return "0"
    if decimals == 0:
        return f"{int(value):,}"
    return f"{value:,.{decimals}f}"


def calculate_growth_rate(current, previous):
    """Calculate growth rate between two values"""
    if pd.isna(current) or pd.isna(previous) or previous == 0:
        return 0
    return ((current - previous) / previous) * 100


def get_date_range_filter(period='last_30_days'):
    """
    Get date range for common periods
    
    Args:
        period: 'last_7_days', 'last_30_days', 'last_90_days', 'this_month', 
                'last_month', 'this_quarter', 'this_year'
    
    Returns:
        Tuple of (start_date, end_date)
    """
    today = datetime.now().date()
    
    if period == 'last_7_days':
        return today - timedelta(days=7), today
    elif period == 'last_30_days':
        return today - timedelta(days=30), today
    elif period == 'last_90_days':
        return today - timedelta(days=90), today
    elif period == 'this_month':
        return today.replace(day=1), today
    elif period == 'last_month':
        last_month = today.replace(day=1) - timedelta(days=1)
        return last_month.replace(day=1), last_month
    elif period == 'this_quarter':
        quarter_start = datetime(today.year, ((today.month - 1) // 3) * 3 + 1, 1).date()
        return quarter_start, today
    elif period == 'this_year':
        return today.replace(month=1, day=1), today
    else:
        return today - timedelta(days=30), today


def classify_performance(value, thresholds):
    """
    Classify performance based on thresholds
    
    Args:
        value: Performance value
        thresholds: Dict with 'excellent', 'good', 'average', 'poor' keys
    
    Returns:
        Classification string
    """
    if value >= thresholds.get('excellent', 90):
        return 'excellent'
    elif value >= thresholds.get('good', 70):
        return 'good'
    elif value >= thresholds.get('average', 50):
        return 'average'
    else:
        return 'poor'


def get_color_for_performance(performance):
    """Get color code for performance level"""
    color_map = {
        'excellent': '#10b981',  # Green
        'good': '#3b82f6',  # Blue
        'average': '#f59e0b',  # Orange
        'poor': '#ef4444'  # Red
    }
    return color_map.get(performance, '#6b7280')  # Gray default


def calculate_percentile(value, series):
    """Calculate percentile rank of a value in a series"""
    if pd.isna(value) or len(series) == 0:
        return 0
    
    return (series < value).sum() / len(series) * 100


def aggregate_by_period(df, date_column, value_column, period='M'):
    """
    Aggregate data by time period
    
    Args:
        df: DataFrame
        date_column: Name of date column
        value_column: Name of value column to aggregate
        period: 'D' (day), 'W' (week), 'M' (month), 'Q' (quarter), 'Y' (year)
    
    Returns:
        DataFrame with aggregated data
    """
    df_copy = df.copy()
    df_copy[date_column] = pd.to_datetime(df_copy[date_column])
    df_copy['period'] = df_copy[date_column].dt.to_period(period)
    
    return df_copy.groupby('period')[value_column].sum().reset_index()


def identify_outliers(series, method='iqr', threshold=1.5):
    """
    Identify outliers in a series
    
    Args:
        series: Pandas Series
        method: 'iqr' (Interquartile Range) or 'zscore'
        threshold: Threshold for outlier detection
    
    Returns:
        Boolean series marking outliers
    """
    if method == 'iqr':
        Q1 = series.quantile(0.25)
        Q3 = series.quantile(0.75)
        IQR = Q3 - Q1
        lower_bound = Q1 - threshold * IQR
        upper_bound = Q3 + threshold * IQR
        return (series < lower_bound) | (series > upper_bound)
    elif method == 'zscore':
        z_scores = np.abs((series - series.mean()) / series.std())
        return z_scores > threshold
    else:
        raise ValueError(f"Unknown method: {method}")


def calculate_customer_lifetime_value(df, customer_id_column, premium_column, date_column):
    """
    Calculate Customer Lifetime Value
    
    Args:
        df: DataFrame with policy data
        customer_id_column: Column name for customer ID
        premium_column: Column name for premium amount
        date_column: Column name for transaction date
    
    Returns:
        DataFrame with CLV per customer
    """
    clv = df.groupby(customer_id_column).agg({
        premium_column: 'sum',
        date_column: ['min', 'max', 'count']
    })
    
    clv.columns = ['total_premium', 'first_purchase', 'last_purchase', 'policy_count']
    clv['customer_tenure_days'] = (clv['last_purchase'] - clv['first_purchase']).dt.days
    clv['avg_premium'] = clv['total_premium'] / clv['policy_count']
    
    return clv


def generate_summary_report(df, metrics):
    """
    Generate a summary report in dictionary format
    
    Args:
        df: DataFrame
        metrics: List of metric names to include
    
    Returns:
        Dictionary with summary statistics
    """
    report = {
        'generated_at': datetime.now().isoformat(),
        'total_records': len(df),
        'metrics': {}
    }
    
    for metric in metrics:
        if metric in df.columns:
            report['metrics'][metric] = {
                'sum': float(df[metric].sum()) if pd.api.types.is_numeric_dtype(df[metric]) else None,
                'mean': float(df[metric].mean()) if pd.api.types.is_numeric_dtype(df[metric]) else None,
                'median': float(df[metric].median()) if pd.api.types.is_numeric_dtype(df[metric]) else None,
                'min': float(df[metric].min()) if pd.api.types.is_numeric_dtype(df[metric]) else None,
                'max': float(df[metric].max()) if pd.api.types.is_numeric_dtype(df[metric]) else None,
                'unique_count': int(df[metric].nunique())
            }
    
    return report


def export_to_excel(df, filename, sheet_name='Data'):
    """
    Export DataFrame to Excel with formatting
    
    Args:
        df: DataFrame to export
        filename: Output filename
        sheet_name: Name of the Excel sheet
    """
    with pd.ExcelWriter(filename, engine='openpyxl') as writer:
        df.to_excel(writer, sheet_name=sheet_name, index=False)
        
        # Get worksheet
        worksheet = writer.sheets[sheet_name]
        
        # Auto-adjust column widths
        for column in worksheet.columns:
            max_length = 0
            column_letter = column[0].column_letter
            for cell in column:
                try:
                    if len(str(cell.value)) > max_length:
                        max_length = len(cell.value)
                except:
                    pass
            adjusted_width = min(max_length + 2, 50)
            worksheet.column_dimensions[column_letter].width = adjusted_width


def safe_divide(numerator, denominator, default=0):
    """Safely divide two numbers, returning default if denominator is 0"""
    try:
        if denominator == 0 or pd.isna(denominator):
            return default
        return numerator / denominator
    except:
        return default


def parse_json_column(series, key):
    """
    Parse JSON column and extract specific key
    
    Args:
        series: Pandas Series containing JSON strings
        key: Key to extract from JSON
    
    Returns:
        Series with extracted values
    """
    def extract_value(json_str):
        try:
            if pd.isna(json_str) or json_str == '':
                return None
            data = json.loads(json_str) if isinstance(json_str, str) else json_str
            return data.get(key)
        except:
            return None
    
    return series.apply(extract_value)


def create_cohort_analysis(df, customer_id_column, date_column, metric_column):
    """
    Create cohort analysis DataFrame
    
    Args:
        df: DataFrame with transaction data
        customer_id_column: Column name for customer ID
        date_column: Column name for transaction date
        metric_column: Column name for metric to analyze
    
    Returns:
        DataFrame with cohort analysis
    """
    df_copy = df.copy()
    df_copy[date_column] = pd.to_datetime(df_copy[date_column])
    df_copy['order_month'] = df_copy[date_column].dt.to_period('M')
    
    # Get first purchase month for each customer
    df_copy['cohort'] = df_copy.groupby(customer_id_column)[date_column].transform('min').dt.to_period('M')
    
    # Calculate periods since cohort
    df_copy['periods'] = (df_copy['order_month'] - df_copy['cohort']).apply(lambda x: x.n)
    
    # Aggregate
    cohort_data = df_copy.groupby(['cohort', 'periods'])[metric_column].sum().reset_index()
    
    # Pivot
    cohort_pivot = cohort_data.pivot(index='cohort', columns='periods', values=metric_column)
    
    return cohort_pivot


def moving_average(series, window=7):
    """Calculate moving average"""
    return series.rolling(window=window, min_periods=1).mean()


def detect_seasonality(df, date_column, value_column):
    """
    Detect seasonality patterns in data
    
    Args:
        df: DataFrame
        date_column: Name of date column
        value_column: Name of value column
    
    Returns:
        Dictionary with seasonality insights
    """
    df_copy = df.copy()
    df_copy[date_column] = pd.to_datetime(df_copy[date_column])
    
    # Add time features
    df_copy['month'] = df_copy[date_column].dt.month
    df_copy['quarter'] = df_copy[date_column].dt.quarter
    df_copy['day_of_week'] = df_copy[date_column].dt.dayofweek
    
    # Calculate averages
    monthly_avg = df_copy.groupby('month')[value_column].mean()
    quarterly_avg = df_copy.groupby('quarter')[value_column].mean()
    dow_avg = df_copy.groupby('day_of_week')[value_column].mean()
    
    return {
        'best_month': int(monthly_avg.idxmax()),
        'worst_month': int(monthly_avg.idxmin()),
        'best_quarter': int(quarterly_avg.idxmax()),
        'worst_quarter': int(quarterly_avg.idxmin()),
        'best_day_of_week': int(dow_avg.idxmax()),
        'worst_day_of_week': int(dow_avg.idxmin()),
        'monthly_variation_pct': float((monthly_avg.max() - monthly_avg.min()) / monthly_avg.mean() * 100)
    }

