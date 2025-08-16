"""
DataWizrd v2.0 - AI Cleaning Assistant

This module provides intelligent data cleaning suggestions and automated fixes.
Analyzes data quality issues and provides actionable recommendations.

Features:
- Automatic detection of data quality issues
- One-click cleaning suggestions
- Data preprocessing recommendations
- Missing value treatment options
- Outlier detection and handling
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Any, Optional, Callable
from scipy import stats


class CleaningAssistant:
    """
    AI-powered data cleaning assistant that automatically detects data quality issues
    and provides actionable suggestions for improvement.
    """
    
    def __init__(self):
        """Initialize the CleaningAssistant."""
        self.issues: Dict[str, List[Dict]] = {}
        self.cleaning_functions: Dict[str, Callable] = {}
        self._register_cleaning_functions()
    
    def _register_cleaning_functions(self):
        """Register available cleaning functions."""
        self.cleaning_functions = {
            'impute_mean': self._impute_with_mean,
            'impute_median': self._impute_with_median,
            'impute_mode': self._impute_with_mode,
            'remove_column': self._remove_column,
            'remove_outliers_iqr': self._remove_outliers_iqr,
            'cap_outliers_iqr': self._cap_outliers_iqr,
            'remove_duplicates': self._remove_duplicates,
            'standardize_text': self._standardize_text,
            'encode_categorical': self._encode_categorical
        }
    
    def analyze_data_quality(self, df: pd.DataFrame, column_stats: Dict[str, Dict]) -> Dict[str, List[Dict]]:
        """
        Analyze data quality and detect issues.
        
        Args:
            df: DataFrame to analyze
            column_stats: Pre-computed column statistics
            
        Returns:
            Dictionary categorizing different types of issues found
        """
        self.issues = {
            'missing_data': [],
            'outliers': [],
            'duplicates': [],
            'data_types': [],
            'cardinality': [],
            'variance': [],
            'text_quality': []
        }
        
        # Check for missing data issues
        self._detect_missing_data_issues(df, column_stats)
        
        # Check for outliers in numeric columns
        self._detect_outlier_issues(df, column_stats)
        
        # Check for duplicate rows
        self._detect_duplicate_issues(df)
        
        # Check for data type issues
        self._detect_data_type_issues(df, column_stats)
        
        # Check for cardinality issues
        self._detect_cardinality_issues(df, column_stats)
        
        # Check for variance issues
        self._detect_variance_issues(df, column_stats)
        
        # Check for text quality issues
        self._detect_text_quality_issues(df, column_stats)
        
        return self.issues
    
    def _detect_missing_data_issues(self, df: pd.DataFrame, column_stats: Dict[str, Dict]):
        """Detect missing data issues and suggest solutions."""
        for col, stats in column_stats.items():
            null_percentage = stats.get('null_percentage', 0)
            
            if null_percentage > 0:
                suggestions = []
                severity = 'low'
                
                if null_percentage > 70:
                    severity = 'high'
                    suggestions.extend([
                        {
                            'action': 'remove_column',
                            'description': 'Remove column (too much missing data)',
                            'function': 'remove_column',
                            'parameters': {'column': col}
                        }
                    ])
                elif null_percentage > 30:
                    severity = 'medium'
                
                if severity != 'high':
                    if pd.api.types.is_numeric_dtype(df[col]):
                        suggestions.extend([
                            {
                                'action': 'impute_median',
                                'description': 'Fill with median value',
                                'function': 'impute_median',
                                'parameters': {'column': col}
                            },
                            {
                                'action': 'impute_mean',
                                'description': 'Fill with mean value',
                                'function': 'impute_mean',
                                'parameters': {'column': col}
                            }
                        ])
                    else:
                        suggestions.append({
                            'action': 'impute_mode',
                            'description': 'Fill with most frequent value',
                            'function': 'impute_mode',
                            'parameters': {'column': col}
                        })
                
                self.issues['missing_data'].append({
                    'column': col,
                    'issue': f'Missing data: {null_percentage:.1f}% ({stats["null_count"]} values)',
                    'severity': severity,
                    'suggestions': suggestions
                })
    
    def _detect_outlier_issues(self, df: pd.DataFrame, column_stats: Dict[str, Dict]):
        """Detect outlier issues in numeric columns."""
        for col, stats in column_stats.items():
            if 'outlier_percentage' in stats and stats['outlier_percentage'] > 1:
                outlier_percentage = stats['outlier_percentage']
                severity = 'low'
                
                if outlier_percentage > 10:
                    severity = 'high'
                elif outlier_percentage > 5:
                    severity = 'medium'
                
                suggestions = [
                    {
                        'action': 'cap_outliers_iqr',
                        'description': 'Cap outliers at IQR boundaries',
                        'function': 'cap_outliers_iqr',
                        'parameters': {'column': col}
                    },
                    {
                        'action': 'remove_outliers_iqr',
                        'description': 'Remove outlier rows',
                        'function': 'remove_outliers_iqr',
                        'parameters': {'column': col}
                    }
                ]
                
                self.issues['outliers'].append({
                    'column': col,
                    'issue': f'Outliers detected: {outlier_percentage:.1f}% of values',
                    'severity': severity,
                    'suggestions': suggestions
                })
    
    def _detect_duplicate_issues(self, df: pd.DataFrame):
        """Detect duplicate row issues."""
        duplicate_count = df.duplicated().sum()
        if duplicate_count > 0:
            duplicate_percentage = (duplicate_count / len(df)) * 100
            severity = 'low' if duplicate_percentage < 5 else 'medium' if duplicate_percentage < 15 else 'high'
            
            self.issues['duplicates'].append({
                'column': 'All columns',
                'issue': f'Duplicate rows: {duplicate_count} ({duplicate_percentage:.1f}%)',
                'severity': severity,
                'suggestions': [{
                    'action': 'remove_duplicates',
                    'description': 'Remove duplicate rows',
                    'function': 'remove_duplicates',
                    'parameters': {}
                }]
            })
    
    def _detect_data_type_issues(self, df: pd.DataFrame, column_stats: Dict[str, Dict]):
        """Detect potential data type optimization issues."""
        for col in df.columns:
            if df[col].dtype == 'object':
                # Check if numeric data is stored as string
                non_null_data = df[col].dropna()
                if len(non_null_data) > 0:
                    try:
                        # Try to convert to numeric
                        numeric_conversion = pd.to_numeric(non_null_data, errors='coerce')
                        if not numeric_conversion.isna().all():
                            conversion_success_rate = (1 - numeric_conversion.isna().sum() / len(non_null_data)) * 100
                            if conversion_success_rate > 80:
                                self.issues['data_types'].append({
                                    'column': col,
                                    'issue': f'Numeric data stored as text ({conversion_success_rate:.1f}% convertible)',
                                    'severity': 'medium',
                                    'suggestions': [{
                                        'action': 'convert_to_numeric',
                                        'description': 'Convert to numeric type',
                                        'function': 'convert_to_numeric',
                                        'parameters': {'column': col}
                                    }]
                                })
                    except:
                        pass
    
    def _detect_cardinality_issues(self, df: pd.DataFrame, column_stats: Dict[str, Dict]):
        """Detect high cardinality issues in categorical columns."""
        for col, stats in column_stats.items():
            if stats['dtype'] in ['object', 'category']:
                unique_percentage = stats.get('unique_percentage', 0)
                unique_count = stats.get('unique_count', 0)
                
                if unique_percentage > 95 and unique_count > 50:
                    self.issues['cardinality'].append({
                        'column': col,
                        'issue': f'Very high cardinality: {unique_count} unique values ({unique_percentage:.1f}%)',
                        'severity': 'medium',
                        'suggestions': [{
                            'action': 'consider_removal',
                            'description': 'Consider removing or feature engineering',
                            'function': 'remove_column',
                            'parameters': {'column': col}
                        }]
                    })
                elif unique_count == 1:
                    self.issues['cardinality'].append({
                        'column': col,
                        'issue': 'Constant value (no variation)',
                        'severity': 'high',
                        'suggestions': [{
                            'action': 'remove_column',
                            'description': 'Remove constant column',
                            'function': 'remove_column',
                            'parameters': {'column': col}
                        }]
                    })
    
    def _detect_variance_issues(self, df: pd.DataFrame, column_stats: Dict[str, Dict]):
        """Detect zero or near-zero variance issues."""
        for col, stats in column_stats.items():
            if 'std' in stats:
                if stats['std'] == 0:
                    self.issues['variance'].append({
                        'column': col,
                        'issue': 'Zero variance (constant values)',
                        'severity': 'high',
                        'suggestions': [{
                            'action': 'remove_column',
                            'description': 'Remove zero-variance column',
                            'function': 'remove_column',
                            'parameters': {'column': col}
                        }]
                    })
                elif 'mean' in stats and stats['mean'] != 0:
                    coefficient_of_variation = stats['std'] / abs(stats['mean'])
                    if coefficient_of_variation < 0.01:
                        self.issues['variance'].append({
                            'column': col,
                            'issue': 'Very low variance (limited information)',
                            'severity': 'medium',
                            'suggestions': [{
                                'action': 'consider_removal',
                                'description': 'Consider removing low-variance column',
                                'function': 'remove_column',
                                'parameters': {'column': col}
                            }]
                        })
    
    def _detect_text_quality_issues(self, df: pd.DataFrame, column_stats: Dict[str, Dict]):
        """Detect text quality issues in string columns."""
        for col in df.columns:
            if df[col].dtype == 'object':
                non_null_data = df[col].dropna().astype(str)
                if len(non_null_data) > 0:
                    # Check for inconsistent capitalization
                    different_cases = set()
                    for value in non_null_data.unique()[:100]:  # Check first 100 unique values
                        different_cases.add(value.lower())
                        if len(different_cases) < len(set([value.lower(), value.upper(), value.title()])):
                            # Found inconsistent casing
                            self.issues['text_quality'].append({
                                'column': col,
                                'issue': 'Inconsistent text capitalization',
                                'severity': 'low',
                                'suggestions': [{
                                    'action': 'standardize_text',
                                    'description': 'Standardize text case',
                                    'function': 'standardize_text',
                                    'parameters': {'column': col, 'method': 'lower'}
                                }]
                            })
                            break
    
    def apply_cleaning_action(self, df: pd.DataFrame, action: Dict[str, Any]) -> pd.DataFrame:
        """
        Apply a specific cleaning action to the DataFrame.
        
        Args:
            df: DataFrame to clean
            action: Dictionary containing cleaning action details
            
        Returns:
            Cleaned DataFrame
        """
        function_name = action.get('function')
        parameters = action.get('parameters', {})
        
        if function_name in self.cleaning_functions:
            try:
                return self.cleaning_functions[function_name](df.copy(), **parameters)
            except Exception as e:
                print(f"Error applying cleaning action {function_name}: {e}")
                return df
        else:
            print(f"Unknown cleaning function: {function_name}")
            return df
    
    # Cleaning function implementations
    def _impute_with_mean(self, df: pd.DataFrame, column: str) -> pd.DataFrame:
        """Impute missing values with mean."""
        if column in df.columns and pd.api.types.is_numeric_dtype(df[column]):
            mean_value = df[column].mean()
            df[column] = df[column].fillna(mean_value)
        return df
    
    def _impute_with_median(self, df: pd.DataFrame, column: str) -> pd.DataFrame:
        """Impute missing values with median."""
        if column in df.columns and pd.api.types.is_numeric_dtype(df[column]):
            median_value = df[column].median()
            df[column] = df[column].fillna(median_value)
        return df
    
    def _impute_with_mode(self, df: pd.DataFrame, column: str) -> pd.DataFrame:
        """Impute missing values with mode."""
        if column in df.columns:
            mode_values = df[column].mode()
            if len(mode_values) > 0:
                df[column] = df[column].fillna(mode_values[0])
        return df
    
    def _remove_column(self, df: pd.DataFrame, column: str) -> pd.DataFrame:
        """Remove a column from the DataFrame."""
        if column in df.columns:
            df = df.drop(columns=[column])
        return df
    
    def _remove_outliers_iqr(self, df: pd.DataFrame, column: str) -> pd.DataFrame:
        """Remove outliers using IQR method."""
        if column in df.columns and pd.api.types.is_numeric_dtype(df[column]):
            q1 = df[column].quantile(0.25)
            q3 = df[column].quantile(0.75)
            iqr = q3 - q1
            lower_bound = q1 - 1.5 * iqr
            upper_bound = q3 + 1.5 * iqr
            df = df[(df[column] >= lower_bound) & (df[column] <= upper_bound)]
        return df
    
    def _cap_outliers_iqr(self, df: pd.DataFrame, column: str) -> pd.DataFrame:
        """Cap outliers at IQR boundaries."""
        if column in df.columns and pd.api.types.is_numeric_dtype(df[column]):
            q1 = df[column].quantile(0.25)
            q3 = df[column].quantile(0.75)
            iqr = q3 - q1
            lower_bound = q1 - 1.5 * iqr
            upper_bound = q3 + 1.5 * iqr
            df[column] = df[column].clip(lower=lower_bound, upper=upper_bound)
        return df
    
    def _remove_duplicates(self, df: pd.DataFrame) -> pd.DataFrame:
        """Remove duplicate rows."""
        return df.drop_duplicates()
    
    def _standardize_text(self, df: pd.DataFrame, column: str, method: str = 'lower') -> pd.DataFrame:
        """Standardize text case."""
        if column in df.columns and df[column].dtype == 'object':
            if method == 'lower':
                df[column] = df[column].astype(str).str.lower()
            elif method == 'upper':
                df[column] = df[column].astype(str).str.upper()
            elif method == 'title':
                df[column] = df[column].astype(str).str.title()
        return df
    
    def _encode_categorical(self, df: pd.DataFrame, column: str) -> pd.DataFrame:
        """Encode categorical variables."""
        if column in df.columns and df[column].dtype == 'object':
            df[column] = pd.Categorical(df[column]).codes
        return df
    
    def get_cleaning_summary(self) -> Dict[str, Any]:
        """
        Get a summary of all detected issues.
        
        Returns:
            Summary dictionary with issue counts and priorities
        """
        summary = {
            'total_issues': 0,
            'high_priority': 0,
            'medium_priority': 0,
            'low_priority': 0,
            'categories': {}
        }
        
        for category, issues in self.issues.items():
            summary['categories'][category] = len(issues)
            summary['total_issues'] += len(issues)
            
            for issue in issues:
                severity = issue.get('severity', 'low')
                if severity == 'high':
                    summary['high_priority'] += 1
                elif severity == 'medium':
                    summary['medium_priority'] += 1
                else:
                    summary['low_priority'] += 1
        
        return summary
