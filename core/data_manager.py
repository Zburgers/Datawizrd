"""
DataWizrd v2.0 - Core Data Management

This module handles all data loading, processing, and caching operations.
Designed for efficient handling of large datasets with chunked loading and caching.

Features:
- Efficient CSV loading with chunking for large files
- Data preprocessing and cleaning
- Column type inference and optimization
- Data caching for performance
- Memory-efficient data operations
"""

import pandas as pd
import numpy as np
from typing import Optional, Dict, List, Tuple, Any
from pathlib import Path
import warnings

# Suppress pandas warnings for cleaner output
warnings.filterwarnings('ignore', category=pd.errors.DtypeWarning)


class DataManager:
    """
    Manages data loading, processing, and caching for the DataWizrd application.
    
    This class provides efficient data handling capabilities including:
    - Chunked loading for large CSV files
    - Data type optimization
    - Column analysis and statistics
    - Data preprocessing utilities
    """
    
    def __init__(self):
        """Initialize the DataManager with empty state."""
        self.df: Optional[pd.DataFrame] = None
        self.file_path: Optional[str] = None
        self.file_info: Dict[str, Any] = {}
        self.column_stats: Dict[str, Dict] = {}
        self._chunk_size = 10000  # Default chunk size for large files
        
    def load_csv(self, file_path: str, preview_rows: int = 1000) -> bool:
        """
        Load a CSV file with automatic optimization and error handling.
        
        Args:
            file_path: Path to the CSV file
            preview_rows: Number of rows to load initially for preview
            
        Returns:
            bool: True if loading successful, False otherwise
        """
        try:
            self.file_path = file_path
            file_path_obj = Path(file_path)
            
            # Get basic file information
            self.file_info = {
                'name': file_path_obj.name,
                'size_mb': file_path_obj.stat().st_size / (1024 * 1024),
                'path': str(file_path_obj.absolute())
            }
            
            # For large files, use chunked loading with preview
            if self.file_info['size_mb'] > 100:  # Files larger than 100MB
                return self._load_large_csv(file_path, preview_rows)
            else:
                return self._load_standard_csv(file_path)
                
        except Exception as e:
            print(f"Error loading CSV: {e}")
            return False
    
    def _load_standard_csv(self, file_path: str) -> bool:
        """Load a standard-sized CSV file."""
        try:
            # Read with optimized settings
            self.df = pd.read_csv(
                file_path,
                low_memory=False,
                encoding='utf-8',
                on_bad_lines='skip'
            )
            
            # Optimize data types
            self._optimize_datatypes()
            
            # Generate column statistics
            self._generate_column_stats()
            
            # Update file info with data details
            self.file_info.update({
                'rows': len(self.df),
                'columns': len(self.df.columns),
                'memory_usage_mb': self.df.memory_usage(deep=True).sum() / (1024 * 1024)
            })
            
            return True
            
        except Exception as e:
            print(f"Error in standard CSV loading: {e}")
            return False
    
    def _load_large_csv(self, file_path: str, preview_rows: int) -> bool:
        """Load a large CSV file with chunking and preview."""
        try:
            # First, load a preview for initial analysis
            self.df = pd.read_csv(
                file_path,
                nrows=preview_rows,
                low_memory=False,
                encoding='utf-8',
                on_bad_lines='skip'
            )
            
            # Get total row count by reading the file
            total_rows = sum(1 for _ in open(file_path, 'r', encoding='utf-8')) - 1  # -1 for header
            
            # Optimize data types on preview
            self._optimize_datatypes()
            
            # Generate basic stats on preview
            self._generate_column_stats()
            
            # Update file info
            self.file_info.update({
                'rows': total_rows,
                'columns': len(self.df.columns),
                'memory_usage_mb': self.df.memory_usage(deep=True).sum() / (1024 * 1024),
                'is_preview': True,
                'preview_rows': preview_rows
            })
            
            return True
            
        except Exception as e:
            print(f"Error in large CSV loading: {e}")
            return False
    
    def _optimize_datatypes(self):
        """Optimize data types to reduce memory usage."""
        if self.df is None:
            return
            
        for col in self.df.columns:
            col_data = self.df[col]
            
            # Skip if all NaN
            if col_data.isna().all():
                continue
                
            # Optimize numeric columns
            if pd.api.types.is_numeric_dtype(col_data):
                # Try to downcast integers
                if pd.api.types.is_integer_dtype(col_data):
                    self.df[col] = pd.to_numeric(col_data, downcast='integer')
                # Try to downcast floats
                elif pd.api.types.is_float_dtype(col_data):
                    self.df[col] = pd.to_numeric(col_data, downcast='float')
            
            # Optimize string columns with low cardinality
            elif pd.api.types.is_object_dtype(col_data):
                unique_ratio = col_data.nunique() / len(col_data)
                if unique_ratio < 0.5:  # Less than 50% unique values
                    self.df[col] = col_data.astype('category')
    
    def _generate_column_stats(self):
        """Generate comprehensive statistics for all columns."""
        if self.df is None:
            return
            
        self.column_stats = {}
        
        for col in self.df.columns:
            col_data = self.df[col]
            stats = {
                'dtype': str(col_data.dtype),
                'non_null_count': col_data.count(),
                'null_count': col_data.isna().sum(),
                'null_percentage': (col_data.isna().sum() / len(col_data)) * 100,
                'unique_count': col_data.nunique(),
                'unique_percentage': (col_data.nunique() / len(col_data)) * 100
            }
            
            # Add numeric-specific stats
            if pd.api.types.is_numeric_dtype(col_data):
                numeric_data = col_data.dropna()
                if len(numeric_data) > 0:
                    stats.update({
                        'mean': numeric_data.mean(),
                        'median': numeric_data.median(),
                        'std': numeric_data.std(),
                        'min': numeric_data.min(),
                        'max': numeric_data.max(),
                        'q25': numeric_data.quantile(0.25),
                        'q75': numeric_data.quantile(0.75)
                    })
                    
                    # Detect potential outliers using IQR
                    q1, q3 = stats['q25'], stats['q75']
                    iqr = q3 - q1
                    lower_bound = q1 - 1.5 * iqr
                    upper_bound = q3 + 1.5 * iqr
                    outliers = ((numeric_data < lower_bound) | (numeric_data > upper_bound)).sum()
                    stats['outlier_count'] = outliers
                    stats['outlier_percentage'] = (outliers / len(numeric_data)) * 100
            
            # Add categorical-specific stats
            elif pd.api.types.is_object_dtype(col_data) or pd.api.types.is_categorical_dtype(col_data):
                non_null_data = col_data.dropna()
                if len(non_null_data) > 0:
                    value_counts = non_null_data.value_counts()
                    stats.update({
                        'most_frequent': value_counts.index[0] if len(value_counts) > 0 else None,
                        'most_frequent_count': value_counts.iloc[0] if len(value_counts) > 0 else 0,
                        'least_frequent': value_counts.index[-1] if len(value_counts) > 0 else None,
                        'least_frequent_count': value_counts.iloc[-1] if len(value_counts) > 0 else 0
                    })
            
            self.column_stats[col] = stats
    
    def get_preview_data(self, max_rows: int = 100) -> pd.DataFrame:
        """
        Get a preview of the data for display purposes.
        
        Args:
            max_rows: Maximum number of rows to return
            
        Returns:
            DataFrame with preview data
        """
        if self.df is None:
            return pd.DataFrame()
            
        return self.df.head(max_rows)
    
    def get_column_info(self) -> Dict[str, Dict]:
        """Get detailed information about all columns."""
        return self.column_stats.copy()
    
    def get_file_info(self) -> Dict[str, Any]:
        """Get information about the loaded file."""
        return self.file_info.copy()
    
    def get_numeric_columns(self) -> List[str]:
        """Get list of numeric column names."""
        if self.df is None:
            return []
        return self.df.select_dtypes(include=[np.number]).columns.tolist()
    
    def get_categorical_columns(self) -> List[str]:
        """Get list of categorical column names."""
        if self.df is None:
            return []
        return self.df.select_dtypes(include=['object', 'category']).columns.tolist()
    
    def get_selected_data(self, selected_columns: List[str], max_rows: Optional[int] = None) -> pd.DataFrame:
        """
        Get a subset of data with selected columns and rows.
        
        Args:
            selected_columns: List of column names to include
            max_rows: Maximum number of rows to include (None for all)
            
        Returns:
            DataFrame with selected data
        """
        if self.df is None:
            return pd.DataFrame()
            
        # Filter columns
        available_columns = [col for col in selected_columns if col in self.df.columns]
        
        if not available_columns:
            return pd.DataFrame()
            
        result_df = self.df[available_columns]
        
        # Limit rows if specified
        if max_rows is not None:
            result_df = result_df.head(max_rows)
            
        return result_df
    
    def export_to_csv(self, output_path: str, selected_columns: List[str], max_rows: Optional[int] = None) -> bool:
        """
        Export selected data to a new CSV file.
        
        Args:
            output_path: Path for the output CSV file
            selected_columns: List of column names to include
            max_rows: Maximum number of rows to include
            
        Returns:
            bool: True if export successful, False otherwise
        """
        try:
            data_to_export = self.get_selected_data(selected_columns, max_rows)
            
            if data_to_export.empty:
                return False
                
            data_to_export.to_csv(output_path, index=False)
            return True
            
        except Exception as e:
            print(f"Error exporting CSV: {e}")
            return False
    
    def detect_data_quality_issues(self) -> Dict[str, List[Dict]]:
        """
        Detect common data quality issues for the cleaning assistant.
        
        Returns:
            Dictionary with categories of issues found
        """
        if self.df is None:
            return {}
            
        issues = {
            'missing_data': [],
            'outliers': [],
            'high_cardinality': [],
            'low_variance': [],
            'data_type': []
        }
        
        for col, stats in self.column_stats.items():
            # Check for high missing data
            if stats['null_percentage'] > 20:
                issues['missing_data'].append({
                    'column': col,
                    'issue': f"High missing data: {stats['null_percentage']:.1f}%",
                    'suggestion': 'Consider imputation or removal',
                    'severity': 'high' if stats['null_percentage'] > 50 else 'medium'
                })
            
            # Check for high cardinality in categorical columns
            if stats['dtype'] in ['object', 'category'] and stats['unique_percentage'] > 90:
                issues['high_cardinality'].append({
                    'column': col,
                    'issue': f"Very high cardinality: {stats['unique_count']} unique values",
                    'suggestion': 'Consider feature engineering or removal',
                    'severity': 'medium'
                })
            
            # Check for low variance in numeric columns
            if 'std' in stats and stats['std'] == 0:
                issues['low_variance'].append({
                    'column': col,
                    'issue': "Zero variance (constant values)",
                    'suggestion': 'Consider removal as it provides no information',
                    'severity': 'high'
                })
            
            # Check for outliers in numeric columns
            if 'outlier_percentage' in stats and stats['outlier_percentage'] > 5:
                issues['outliers'].append({
                    'column': col,
                    'issue': f"High outlier percentage: {stats['outlier_percentage']:.1f}%",
                    'suggestion': 'Review and consider outlier treatment',
                    'severity': 'medium' if stats['outlier_percentage'] < 15 else 'high'
                })
        
        return issues
