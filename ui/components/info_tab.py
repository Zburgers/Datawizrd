"""
DataWizrd v2.0 - Dataset Info Tab Component

This module contains the dataset info tab for displaying comprehensive dataset information
in a modern, organized format.

Features:
- Dataset overview and metadata
- Column-wise detailed statistics
- Data type information
- Missing value analysis
- Memory usage breakdown
"""

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QScrollArea, QLabel, 
    QTableWidget, QTableWidgetItem, QTabWidget, QFrame,
    QGridLayout, QProgressBar
)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont
import pandas as pd
from typing import Dict, Any


class InfoCard(QWidget):
    """A card widget for displaying dataset information."""
    
    def __init__(self, title: str, content: str, icon: str = "ℹ️"):
        """Initialize an info card."""
        super().__init__()
        self.setup_ui(title, content, icon)
        self.apply_styling()
    
    def setup_ui(self, title: str, content: str, icon: str):
        """Setup the info card UI."""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(8)
        
        # Header with icon and title
        header_layout = QHBoxLayout()
        
        icon_label = QLabel(icon)
        icon_label.setObjectName("cardIcon")
        header_layout.addWidget(icon_label)
        
        title_label = QLabel(title)
        title_label.setObjectName("cardTitle")
        header_layout.addWidget(title_label)
        
        header_layout.addStretch()
        layout.addLayout(header_layout)
        
        # Content
        content_label = QLabel(content)
        content_label.setObjectName("cardContent")
        content_label.setWordWrap(True)
        layout.addWidget(content_label)
    
    def apply_styling(self):
        """Apply styling to the info card."""
        self.setObjectName("infoCard")
        
        style = """
        QWidget#infoCard {
            background-color: #2d2d2d;
            border: 1px solid #404040;
            border-radius: 8px;
            margin: 4px;
        }
        
        QWidget#infoCard:hover {
            border-color: #0078d7;
            background-color: #353535;
        }
        
        QLabel#cardIcon {
            font-size: 20px;
            margin-right: 8px;
        }
        
        QLabel#cardTitle {
            color: #ffffff;
            font-size: 14px;
            font-weight: bold;
        }
        
        QLabel#cardContent {
            color: #b3b3b3;
            font-size: 13px;
            line-height: 1.4;
        }
        """
        
        self.setStyleSheet(style)


class InfoTab(QWidget):
    """
    Dataset info tab component for displaying comprehensive dataset information.
    
    Provides detailed information about:
    - Dataset metadata and overview
    - Column statistics and data types
    - Missing value analysis
    - Memory usage breakdown
    """
    
    def __init__(self):
        """Initialize the info tab."""
        super().__init__()
        self.setup_ui()
        self.apply_styling()
    
    def setup_ui(self):
        """Setup the info tab user interface."""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(16)
        
        # Tab title
        title = QLabel("ℹ️ Dataset Information")
        title.setObjectName("tabTitle")
        layout.addWidget(title)
        
        # Create scroll area for content
        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        
        # Main content widget
        content_widget = QWidget()
        self.content_layout = QVBoxLayout(content_widget)
        self.content_layout.setSpacing(20)
        
        # Setup info sections
        self.setup_overview_section()
        self.setup_columns_section()
        
        scroll_area.setWidget(content_widget)
        layout.addWidget(scroll_area)
    
    def setup_overview_section(self):
        """Setup the dataset overview section."""
        # Section title
        overview_title = QLabel("📊 Dataset Overview")
        overview_title.setObjectName("sectionTitle")
        self.content_layout.addWidget(overview_title)
        
        # Overview cards grid
        self.overview_layout = QGridLayout()
        overview_widget = QWidget()
        overview_widget.setLayout(self.overview_layout)
        self.content_layout.addWidget(overview_widget)
        
        # Create placeholder cards
        self.create_placeholder_overview()
    
    def setup_columns_section(self):
        """Setup the columns information section."""
        # Section title
        columns_title = QLabel("📋 Column Details")
        columns_title.setObjectName("sectionTitle")
        self.content_layout.addWidget(columns_title)
        
        # Create tab widget for column information
        self.columns_tabs = QTabWidget()
        self.content_layout.addWidget(self.columns_tabs)
        
        # Column statistics table
        self.setup_stats_table()
        
        # Data types summary
        self.setup_types_summary()
        
        # Missing values analysis
        self.setup_missing_analysis()
    
    def setup_stats_table(self):
        """Setup the column statistics table."""
        stats_widget = QWidget()
        stats_layout = QVBoxLayout(stats_widget)
        stats_layout.setContentsMargins(8, 8, 8, 8)
        
        # Table for column statistics
        self.stats_table = QTableWidget()
        self.stats_table.setAlternatingRowColors(True)
        self.stats_table.setSortingEnabled(True)
        stats_layout.addWidget(self.stats_table)
        
        # Add placeholder
        self.create_placeholder_stats()
        
        self.columns_tabs.addTab(stats_widget, "📊 Statistics")
    
    def setup_types_summary(self):
        """Setup the data types summary."""
        types_widget = QWidget()
        types_layout = QVBoxLayout(types_widget)
        types_layout.setContentsMargins(8, 8, 8, 8)
        
        # Types summary container
        self.types_layout = QVBoxLayout()
        types_layout.addLayout(self.types_layout)
        
        # Add placeholder
        self.create_placeholder_types()
        
        types_layout.addStretch()
        self.columns_tabs.addTab(types_widget, "🔤 Data Types")
    
    def setup_missing_analysis(self):
        """Setup the missing values analysis."""
        missing_widget = QWidget()
        missing_layout = QVBoxLayout(missing_widget)
        missing_layout.setContentsMargins(8, 8, 8, 8)
        
        # Missing values container
        self.missing_layout = QVBoxLayout()
        missing_layout.addLayout(self.missing_layout)
        
        # Add placeholder
        self.create_placeholder_missing()
        
        missing_layout.addStretch()
        self.columns_tabs.addTab(missing_widget, "❓ Missing Values")
    
    def apply_styling(self):
        """Apply custom styling to the info tab."""
        self.setObjectName("infoTab")
        
        style = """
        QWidget#infoTab {
            background-color: #1e1e1e;
        }
        
        QLabel#tabTitle {
            color: #ffffff;
            font-size: 20px;
            font-weight: bold;
            margin-bottom: 16px;
            padding: 12px;
            background-color: #2d2d2d;
            border-radius: 8px;
            border-left: 4px solid #0078d7;
        }
        
        QLabel#sectionTitle {
            color: #ffffff;
            font-size: 16px;
            font-weight: bold;
            margin: 16px 0px 8px 0px;
            padding: 8px;
            background-color: #383838;
            border-radius: 4px;
        }
        
        QLabel#placeholderLabel {
            color: #888888;
            font-style: italic;
            font-size: 14px;
            text-align: center;
            padding: 40px;
            background-color: #2d2d2d;
            border: 2px dashed #404040;
            border-radius: 8px;
        }
        
        QTableWidget {
            background-color: #2d2d2d;
            alternate-background-color: #383838;
            border: 1px solid #404040;
            border-radius: 4px;
            gridline-color: #404040;
            selection-background-color: #0078d7;
        }
        
        QTableWidget::item {
            padding: 8px;
            border: none;
            color: #ffffff;
        }
        
        QTableWidget::item:selected {
            background-color: #0078d7;
            color: #ffffff;
        }
        
        QHeaderView::section {
            background-color: #383838;
            color: #ffffff;
            padding: 10px;
            border: none;
            border-right: 1px solid #404040;
            border-bottom: 1px solid #404040;
            font-weight: bold;
        }
        
        QTabWidget::pane {
            border: 1px solid #404040;
            background-color: #2d2d2d;
            border-radius: 4px;
        }
        
        QTabBar::tab {
            background: #383838;
            color: #b3b3b3;
            padding: 8px 16px;
            margin-right: 2px;
            border-top-left-radius: 4px;
            border-top-right-radius: 4px;
            font-weight: 500;
        }
        
        QTabBar::tab:selected {
            background: #0078d7;
            color: #ffffff;
        }
        
        QTabBar::tab:hover:!selected {
            background: #4a4a4a;
            color: #ffffff;
        }
        
        QScrollArea {
            border: none;
            background-color: transparent;
        }
        """
        
        self.setStyleSheet(style)
    
    def create_placeholder_overview(self):
        """Create placeholder overview cards."""
        placeholder = QLabel("Load a dataset to see overview information")
        placeholder.setObjectName("placeholderLabel")
        placeholder.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.overview_layout.addWidget(placeholder, 0, 0, 1, 4)
    
    def create_placeholder_stats(self):
        """Create placeholder for statistics table."""
        self.stats_table.setRowCount(1)
        self.stats_table.setColumnCount(1)
        self.stats_table.setHorizontalHeaderLabels(["Information"])
        
        item = QTableWidgetItem("Load a dataset to see column statistics")
        item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
        self.stats_table.setItem(0, 0, item)
    
    def create_placeholder_types(self):
        """Create placeholder for data types."""
        placeholder = QLabel("Load a dataset to see data type information")
        placeholder.setObjectName("placeholderLabel")
        placeholder.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.types_layout.addWidget(placeholder)
    
    def create_placeholder_missing(self):
        """Create placeholder for missing values."""
        placeholder = QLabel("Load a dataset to see missing value analysis")
        placeholder.setObjectName("placeholderLabel")
        placeholder.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.missing_layout.addWidget(placeholder)
    
    def update_dataset_info(self, file_info: Dict[str, Any], column_info: Dict[str, Dict]):
        """Update the dataset information display."""
        # Update overview
        self.update_overview(file_info, column_info)
        
        # Update column statistics
        self.update_column_stats(column_info)
        
        # Update data types
        self.update_data_types(column_info)
        
        # Update missing values
        self.update_missing_values(column_info)
    
    def update_overview(self, file_info: Dict[str, Any], column_info: Dict[str, Dict]):
        """Update the overview section."""
        # Clear existing overview
        self._clear_overview()
        
        # Calculate summary statistics
        total_columns = len(column_info)
        numeric_columns = len([col for col, info in column_info.items() 
                              if 'mean' in info])
        categorical_columns = total_columns - numeric_columns
        total_missing = sum(info.get('null_count', 0) for info in column_info.values())
        missing_percentage = (total_missing / (file_info.get('rows', 1) * total_columns)) * 100
        
        # Create overview cards
        cards_data = [
            ("📄", "File Name", file_info.get('name', 'Unknown')),
            ("📊", "Dimensions", f"{file_info.get('rows', 0):,} × {file_info.get('columns', 0)}"),
            ("💽", "File Size", f"{file_info.get('size_mb', 0):.1f} MB"),
            ("🧮", "Memory Usage", f"{file_info.get('memory_usage_mb', 0):.1f} MB"),
            ("🔢", "Numeric Columns", str(numeric_columns)),
            ("🔤", "Categorical Columns", str(categorical_columns)),
            ("❓", "Missing Values", f"{total_missing:,} ({missing_percentage:.1f}%)"),
            ("💾", "Data Quality", self._calculate_quality_score(column_info))
        ]
        
        for i, (icon, title, content) in enumerate(cards_data):
            card = InfoCard(title, content, icon)
            row = i // 4
            col = i % 4
            self.overview_layout.addWidget(card, row, col)
    
    def update_column_stats(self, column_info: Dict[str, Dict]):
        """Update the column statistics table."""
        if not column_info:
            self.create_placeholder_stats()
            return
        
        # Prepare table headers
        headers = [
            "Column", "Data Type", "Non-Null", "Null (%)", 
            "Unique", "Mean", "Std", "Min", "Max"
        ]
        
        self.stats_table.setRowCount(len(column_info))
        self.stats_table.setColumnCount(len(headers))
        self.stats_table.setHorizontalHeaderLabels(headers)
        
        # Populate table
        for row, (col_name, info) in enumerate(column_info.items()):
            items = [
                col_name,
                info.get('dtype', 'Unknown'),
                str(info.get('non_null_count', 0)),
                f"{info.get('null_percentage', 0):.1f}%",
                str(info.get('unique_count', 0)),
                f"{info.get('mean', 0):.3f}" if 'mean' in info else "N/A",
                f"{info.get('std', 0):.3f}" if 'std' in info else "N/A",
                f"{info.get('min', 0):.3f}" if 'min' in info else "N/A",
                f"{info.get('max', 0):.3f}" if 'max' in info else "N/A"
            ]
            
            for col, item_text in enumerate(items):
                item = QTableWidgetItem(str(item_text))
                self.stats_table.setItem(row, col, item)
        
        # Auto-resize columns
        self.stats_table.resizeColumnsToContents()
    
    def update_data_types(self, column_info: Dict[str, Dict]):
        """Update the data types summary."""
        # Clear existing types
        self._clear_types()
        
        if not column_info:
            self.create_placeholder_types()
            return
        
        # Group columns by data type
        type_groups = {}
        for col_name, info in column_info.items():
            dtype = info.get('dtype', 'Unknown')
            if dtype not in type_groups:
                type_groups[dtype] = []
            type_groups[dtype].append(col_name)
        
        # Create cards for each data type
        for dtype, columns in type_groups.items():
            icon = self._get_type_icon(dtype)
            title = f"{dtype} ({len(columns)} columns)"
            content = ", ".join(columns[:5])  # Show first 5 columns
            if len(columns) > 5:
                content += f" ... and {len(columns) - 5} more"
            
            card = InfoCard(title, content, icon)
            self.types_layout.addWidget(card)
    
    def update_missing_values(self, column_info: Dict[str, Dict]):
        """Update the missing values analysis."""
        # Clear existing missing info
        self._clear_missing()
        
        if not column_info:
            self.create_placeholder_missing()
            return
        
        # Find columns with missing values
        missing_columns = []
        for col_name, info in column_info.items():
            null_count = info.get('null_count', 0)
            null_percentage = info.get('null_percentage', 0)
            if null_count > 0:
                missing_columns.append((col_name, null_count, null_percentage))
        
        if not missing_columns:
            no_missing_label = QLabel("🎉 No missing values found in the dataset!")
            no_missing_label.setObjectName("placeholderLabel")
            no_missing_label.setStyleSheet("color: #4caf50; border-color: #4caf50;")
            no_missing_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            self.missing_layout.addWidget(no_missing_label)
            return
        
        # Sort by percentage of missing values
        missing_columns.sort(key=lambda x: x[2], reverse=True)
        
        # Create cards for columns with missing values
        for col_name, null_count, null_percentage in missing_columns:
            severity = "🔴" if null_percentage > 50 else "🟡" if null_percentage > 20 else "🟢"
            title = f"{severity} {col_name}"
            content = f"{null_count:,} missing values ({null_percentage:.1f}%)"
            
            # Add severity-based styling
            card = InfoCard(title, content, "❓")
            if null_percentage > 50:
                card.setStyleSheet(card.styleSheet() + "QWidget#infoCard { border-color: #f44336; }")
            elif null_percentage > 20:
                card.setStyleSheet(card.styleSheet() + "QWidget#infoCard { border-color: #ff9800; }")
            else:
                card.setStyleSheet(card.styleSheet() + "QWidget#infoCard { border-color: #4caf50; }")
            
            self.missing_layout.addWidget(card)
    
    def _clear_overview(self):
        """Clear the overview section."""
        while self.overview_layout.count():
            child = self.overview_layout.takeAt(0)
            if child.widget():
                child.widget().setParent(None)
    
    def _clear_types(self):
        """Clear the data types section."""
        while self.types_layout.count():
            child = self.types_layout.takeAt(0)
            if child.widget():
                child.widget().setParent(None)
    
    def _clear_missing(self):
        """Clear the missing values section."""
        while self.missing_layout.count():
            child = self.missing_layout.takeAt(0)
            if child.widget():
                child.widget().setParent(None)
    
    def _get_type_icon(self, dtype: str) -> str:
        """Get appropriate icon for data type."""
        dtype_lower = dtype.lower()
        if 'int' in dtype_lower or 'float' in dtype_lower:
            return "🔢"
        elif 'object' in dtype_lower or 'string' in dtype_lower:
            return "🔤"
        elif 'bool' in dtype_lower:
            return "✅"
        elif 'datetime' in dtype_lower:
            return "📅"
        elif 'category' in dtype_lower:
            return "🏷️"
        else:
            return "❓"
    
    def _calculate_quality_score(self, column_info: Dict[str, Dict]) -> str:
        """Calculate a simple data quality score."""
        if not column_info:
            return "Unknown"
        
        total_columns = len(column_info)
        columns_with_missing = len([col for col, info in column_info.items() 
                                   if info.get('null_percentage', 0) > 0])
        high_missing_columns = len([col for col, info in column_info.items() 
                                   if info.get('null_percentage', 0) > 50])
        
        # Simple scoring algorithm
        score = 100
        score -= (columns_with_missing / total_columns) * 30  # Penalty for any missing
        score -= (high_missing_columns / total_columns) * 50  # Higher penalty for high missing
        
        score = max(0, min(100, score))
        
        if score >= 90:
            return f"Excellent ({score:.0f}%)"
        elif score >= 75:
            return f"Good ({score:.0f}%)"
        elif score >= 60:
            return f"Fair ({score:.0f}%)"
        else:
            return f"Needs Attention ({score:.0f}%)"
