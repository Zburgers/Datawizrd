"""
DataWizrd v2.0 - Worker Threads

This module contains worker threads for background processing to keep the UI responsive.
Handles data analysis, plotting, and other computationally intensive tasks.

Features:
- Analysis worker for feature importance and ML models
- Plot generation worker for visualizations
- Data processing worker for large file operations
- Progress reporting and error handling
"""

from PyQt6.QtCore import QThread, pyqtSignal
import pandas as pd
from typing import Dict, Any, List, Optional

from core.feature_analyzer import FeatureAnalyzer
from core.cleaning_assistant import CleaningAssistant


class AnalysisWorker(QThread):
    """
    Worker thread for running feature analysis and machine learning tasks.
    
    Emits progress updates and results to keep the UI responsive during
    potentially long-running analysis operations.
    """
    
    # Signals
    finished = pyqtSignal(dict)  # Analysis results
    error = pyqtSignal(str)      # Error messages
    progress = pyqtSignal(int)   # Progress percentage
    status = pyqtSignal(str)     # Status messages
    
    def __init__(self, df: pd.DataFrame, target_column: str, analysis_type: str = 'full'):
        """
        Initialize the analysis worker.
        
        Args:
            df: DataFrame to analyze
            target_column: Target column for feature analysis
            analysis_type: Type of analysis ('full', 'feature_only', 'cleaning_only')
        """
        super().__init__()
        self.df = df
        self.target_column = target_column
        self.analysis_type = analysis_type
        self.feature_analyzer = FeatureAnalyzer()
        self.cleaning_assistant = CleaningAssistant()
    
    def run(self):
        """Execute the analysis in the background thread."""
        try:
            results = {}
            
            if self.analysis_type in ['full', 'feature_only']:
                # Feature importance analysis
                self.status.emit("Analyzing feature importance...")
                self.progress.emit(20)
                
                feature_results = self.feature_analyzer.analyze_features(self.df, self.target_column)
                results['feature_analysis'] = feature_results
                
                self.progress.emit(60)
            
            if self.analysis_type in ['full', 'cleaning_only']:
                # Data quality analysis
                self.status.emit("Analyzing data quality...")
                self.progress.emit(80)
                
                # Get column stats for cleaning assistant
                column_stats = self._calculate_column_stats()
                cleaning_issues = self.cleaning_assistant.analyze_data_quality(self.df, column_stats)
                cleaning_summary = self.cleaning_assistant.get_cleaning_summary()
                
                results['cleaning_analysis'] = {
                    'issues': cleaning_issues,
                    'summary': cleaning_summary
                }
            
            # Generate EDA summary
            if self.analysis_type == 'full':
                self.status.emit("Generating EDA summary...")
                eda_summary = self._generate_eda_summary()
                results['eda_summary'] = eda_summary
            
            self.progress.emit(100)
            self.status.emit("Analysis complete")
            self.finished.emit(results)
            
        except Exception as e:
            self.error.emit(f"Analysis failed: {str(e)}")
    
    def _calculate_column_stats(self) -> Dict[str, Dict]:
        """Calculate basic statistics for all columns."""
        stats = {}
        
        for col in self.df.columns:
            col_data = self.df[col]
            col_stats = {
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
                    col_stats.update({
                        'mean': numeric_data.mean(),
                        'median': numeric_data.median(),
                        'std': numeric_data.std(),
                        'min': numeric_data.min(),
                        'max': numeric_data.max(),
                        'q25': numeric_data.quantile(0.25),
                        'q75': numeric_data.quantile(0.75)
                    })
                    
                    # Calculate outliers
                    q1, q3 = col_stats['q25'], col_stats['q75']
                    iqr = q3 - q1
                    lower_bound = q1 - 1.5 * iqr
                    upper_bound = q3 + 1.5 * iqr
                    outliers = ((numeric_data < lower_bound) | (numeric_data > upper_bound)).sum()
                    col_stats['outlier_count'] = outliers
                    col_stats['outlier_percentage'] = (outliers / len(numeric_data)) * 100
            
            stats[col] = col_stats
        
        return stats
    
    def _generate_eda_summary(self) -> str:
        """Generate a comprehensive EDA summary."""
        summary_parts = []
        
        # Dataset overview
        summary_parts.append("=== DATASET OVERVIEW ===")
        summary_parts.append(f"Shape: {self.df.shape[0]:,} rows × {self.df.shape[1]} columns")
        summary_parts.append(f"Memory usage: {self.df.memory_usage(deep=True).sum() / 1024**2:.2f} MB")
        summary_parts.append("")
        
        # Column types
        summary_parts.append("=== COLUMN TYPES ===")
        dtype_counts = self.df.dtypes.value_counts()
        for dtype, count in dtype_counts.items():
            summary_parts.append(f"{dtype}: {count} columns")
        summary_parts.append("")
        
        # Missing data summary
        summary_parts.append("=== MISSING DATA ===")
        missing_data = self.df.isnull().sum()
        missing_data = missing_data[missing_data > 0].sort_values(ascending=False)
        if len(missing_data) > 0:
            for col, missing_count in missing_data.items():
                missing_pct = (missing_count / len(self.df)) * 100
                summary_parts.append(f"{col}: {missing_count:,} ({missing_pct:.1f}%)")
        else:
            summary_parts.append("No missing data found")
        summary_parts.append("")
        
        # Numeric columns summary
        numeric_df = self.df.select_dtypes(include=['number'])
        if not numeric_df.empty:
            summary_parts.append("=== NUMERIC COLUMNS STATISTICS ===")
            desc = numeric_df.describe()
            summary_parts.append(desc.to_string())
            summary_parts.append("")
        
        return "\n".join(summary_parts)


class PlotWorker(QThread):
    """
    Worker thread for generating plots and visualizations.
    
    Handles the creation of charts, histograms, and other visualizations
    without blocking the UI thread.
    """
    
    # Signals
    finished = pyqtSignal(dict)  # Plot data results
    error = pyqtSignal(str)      # Error messages
    progress = pyqtSignal(int)   # Progress percentage
    status = pyqtSignal(str)     # Status messages
    
    def __init__(self, df: pd.DataFrame, plot_types: List[str] = None):
        """
        Initialize the plot worker.
        
        Args:
            df: DataFrame to plot
            plot_types: List of plot types to generate
        """
        super().__init__()
        self.df = df
        self.plot_types = plot_types or ['histograms', 'correlation', 'distributions']
    
    def run(self):
        """Generate plots in the background thread."""
        try:
            plot_data = {}
            total_steps = len(self.plot_types)
            
            for i, plot_type in enumerate(self.plot_types):
                progress = int((i / total_steps) * 100)
                self.progress.emit(progress)
                self.status.emit(f"Generating {plot_type}...")
                
                if plot_type == 'histograms':
                    plot_data['histograms'] = self._generate_histogram_data()
                elif plot_type == 'correlation':
                    plot_data['correlation'] = self._generate_correlation_data()
                elif plot_type == 'distributions':
                    plot_data['distributions'] = self._generate_distribution_data()
                elif plot_type == 'categorical':
                    plot_data['categorical'] = self._generate_categorical_data()
            
            self.progress.emit(100)
            self.status.emit("Plot generation complete")
            self.finished.emit(plot_data)
            
        except Exception as e:
            self.error.emit(f"Plot generation failed: {str(e)}")
    
    def _generate_histogram_data(self) -> Dict[str, Any]:
        """Generate data for histogram plots."""
        histogram_data = {}
        numeric_df = self.df.select_dtypes(include=['number'])
        
        for col in numeric_df.columns:
            non_null_data = self.df[col].dropna()
            if len(non_null_data) > 0:
                histogram_data[col] = {
                    'data': non_null_data.tolist(),
                    'bins': min(50, max(10, int(len(non_null_data) ** 0.5))),
                    'title': f'Distribution of {col}'
                }
        
        return histogram_data
    
    def _generate_correlation_data(self) -> Dict[str, Any]:
        """Generate correlation matrix data."""
        numeric_df = self.df.select_dtypes(include=['number'])
        
        if numeric_df.shape[1] < 2:
            return {}
        
        # Remove columns with zero variance
        numeric_df = numeric_df.loc[:, numeric_df.var() != 0]
        
        if numeric_df.shape[1] < 2:
            return {}
        
        correlation_matrix = numeric_df.corr()
        
        return {
            'matrix': correlation_matrix.values.tolist(),
            'columns': correlation_matrix.columns.tolist(),
            'title': 'Correlation Matrix'
        }
    
    def _generate_distribution_data(self) -> Dict[str, Any]:
        """Generate data for distribution analysis."""
        distribution_data = {}
        numeric_df = self.df.select_dtypes(include=['number'])
        
        for col in numeric_df.columns:
            non_null_data = self.df[col].dropna()
            if len(non_null_data) > 0:
                distribution_data[col] = {
                    'mean': non_null_data.mean(),
                    'median': non_null_data.median(),
                    'std': non_null_data.std(),
                    'skewness': non_null_data.skew(),
                    'kurtosis': non_null_data.kurtosis(),
                    'data': non_null_data.tolist()
                }
        
        return distribution_data
    
    def _generate_categorical_data(self) -> Dict[str, Any]:
        """Generate data for categorical visualizations."""
        categorical_data = {}
        categorical_df = self.df.select_dtypes(include=['object', 'category'])
        
        for col in categorical_df.columns:
            non_null_data = self.df[col].dropna()
            if len(non_null_data) > 0:
                value_counts = non_null_data.value_counts().head(10)  # Top 10 categories
                categorical_data[col] = {
                    'categories': value_counts.index.tolist(),
                    'counts': value_counts.values.tolist(),
                    'title': f'Top Categories in {col}'
                }
        
        return categorical_data


class DataWorker(QThread):
    """
    Worker thread for data processing operations.
    
    Handles large file operations, data transformations, and export operations
    without blocking the UI.
    """
    
    # Signals
    finished = pyqtSignal(dict)  # Processing results
    error = pyqtSignal(str)      # Error messages
    progress = pyqtSignal(int)   # Progress percentage
    status = pyqtSignal(str)     # Status messages
    
    def __init__(self, operation: str, **kwargs):
        """
        Initialize the data worker.
        
        Args:
            operation: Type of operation ('load', 'export', 'transform')
            **kwargs: Operation-specific parameters
        """
        super().__init__()
        self.operation = operation
        self.params = kwargs
    
    def run(self):
        """Execute the data operation in the background thread."""
        try:
            if self.operation == 'load':
                self._load_data()
            elif self.operation == 'export':
                self._export_data()
            elif self.operation == 'transform':
                self._transform_data()
            else:
                self.error.emit(f"Unknown operation: {self.operation}")
                
        except Exception as e:
            self.error.emit(f"Data operation failed: {str(e)}")
    
    def _load_data(self):
        """Load data from file."""
        file_path = self.params.get('file_path')
        if not file_path:
            self.error.emit("No file path provided")
            return
        
        self.status.emit("Loading CSV file...")
        self.progress.emit(10)
        
        # Use the DataManager for loading
        from core.data_manager import DataManager
        data_manager = DataManager()
        
        self.progress.emit(50)
        success = data_manager.load_csv(file_path)
        
        if success:
            self.progress.emit(100)
            self.status.emit("File loaded successfully")
            self.finished.emit({
                'success': True,
                'data_manager': data_manager
            })
        else:
            self.error.emit("Failed to load CSV file")
    
    def _export_data(self):
        """Export data to file."""
        df = self.params.get('dataframe')
        output_path = self.params.get('output_path')
        
        if df is None or output_path is None:
            self.error.emit("Missing dataframe or output path")
            return
        
        self.status.emit("Exporting data...")
        self.progress.emit(50)
        
        df.to_csv(output_path, index=False)
        
        self.progress.emit(100)
        self.status.emit("Export completed")
        self.finished.emit({'success': True, 'path': output_path})
    
    def _transform_data(self):
        """Apply data transformations."""
        df = self.params.get('dataframe')
        transformations = self.params.get('transformations', [])
        
        if df is None:
            self.error.emit("No dataframe provided")
            return
        
        self.status.emit("Applying transformations...")
        
        result_df = df.copy()
        total_transforms = len(transformations)
        
        for i, transform in enumerate(transformations):
            progress = int((i / total_transforms) * 90)
            self.progress.emit(progress)
            
            # Apply transformation based on type
            if transform['type'] == 'remove_column':
                column = transform['column']
                if column in result_df.columns:
                    result_df = result_df.drop(columns=[column])
            
            elif transform['type'] == 'fill_missing':
                column = transform['column']
                method = transform['method']
                if column in result_df.columns:
                    if method == 'mean':
                        result_df[column] = result_df[column].fillna(result_df[column].mean())
                    elif method == 'median':
                        result_df[column] = result_df[column].fillna(result_df[column].median())
                    elif method == 'mode':
                        mode_val = result_df[column].mode()
                        if len(mode_val) > 0:
                            result_df[column] = result_df[column].fillna(mode_val[0])
        
        self.progress.emit(100)
        self.status.emit("Transformations completed")
        self.finished.emit({'success': True, 'dataframe': result_df})
