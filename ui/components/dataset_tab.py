"""
DataWizrd v2.0 - Dataset Tab Component

This module contains the dataset tab for displaying and interacting with the loaded data.
Provides the main data view with table preview and EDA summary.

Features:
- Efficient data table display with pagination
- EDA summary text display
- Basic histogram plots for numeric columns
- Responsive design for large datasets
"""

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QTableWidget, QTableWidgetItem,
    QTextEdit, QSplitter, QLabel, QScrollArea, QTabWidget
)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont
import pandas as pd
from typing import Dict, Any

from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure
import matplotlib.pyplot as plt

# Set matplotlib style
plt.style.use('dark_background')


class DatasetTab(QWidget):
    """
    Dataset tab component for displaying loaded data and basic analysis.
    
    Provides:
    - Data table preview with efficient rendering
    - EDA summary display
    - Basic visualizations
    """
    
    def __init__(self):
        """Initialize the dataset tab."""
        super().__init__()
        self.setup_ui()
        self.apply_styling()
    
    def setup_ui(self):
        """Setup the dataset tab user interface."""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(16)
        
        # Create main splitter (horizontal)
        main_splitter = QSplitter(Qt.Orientation.Horizontal)
        layout.addWidget(main_splitter)
        
        # Left panel: Data table
        self.setup_data_panel(main_splitter)
        
        # Right panel: EDA and plots
        self.setup_analysis_panel(main_splitter)
        
        # Set splitter proportions (70% table, 30% analysis)
        main_splitter.setSizes([700, 300])
    
    def setup_data_panel(self, parent):
        """Setup the data table panel."""
        data_widget = QWidget()
        data_layout = QVBoxLayout(data_widget)
        data_layout.setContentsMargins(0, 0, 8, 0)
        
        # Data table title
        table_title = QLabel("📊 Dataset Preview")
        table_title.setObjectName("panelTitle")
        data_layout.addWidget(table_title)
        
        # Data table
        self.data_table = QTableWidget()
        self.data_table.setAlternatingRowColors(True)
        self.data_table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.data_table.setSortingEnabled(True)
        data_layout.addWidget(self.data_table)
        
        # Table info label
        self.table_info_label = QLabel("No data loaded")
        self.table_info_label.setObjectName("infoLabel")
        data_layout.addWidget(self.table_info_label)
        
        parent.addWidget(data_widget)
    
    def setup_analysis_panel(self, parent):
        """Setup the analysis panel with EDA and plots."""
        analysis_widget = QWidget()
        analysis_layout = QVBoxLayout(analysis_widget)
        analysis_layout.setContentsMargins(8, 0, 0, 0)
        
        # Create tab widget for analysis content
        self.analysis_tabs = QTabWidget()
        analysis_layout.addWidget(self.analysis_tabs)
        
        # EDA Summary tab
        self.setup_eda_tab()
        
        # Plots tab
        self.setup_plots_tab()
        
        parent.addWidget(analysis_widget)
    
    def setup_eda_tab(self):
        """Setup the EDA summary tab."""
        eda_widget = QWidget()
        eda_layout = QVBoxLayout(eda_widget)
        eda_layout.setContentsMargins(8, 8, 8, 8)
        
        # EDA title
        eda_title = QLabel("📈 EDA Summary")
        eda_title.setObjectName("tabTitle")
        eda_layout.addWidget(eda_title)
        
        # EDA text display
        self.eda_text = QTextEdit()
        self.eda_text.setReadOnly(True)
        self.eda_text.setObjectName("edaText")
        
        # Set monospace font for better formatting
        font = QFont("Consolas", 10)
        if not font.exactMatch():
            font = QFont("Courier New", 10)
        self.eda_text.setFont(font)
        
        self.eda_text.setText("Run analysis to see EDA summary...")
        eda_layout.addWidget(self.eda_text)
        
        self.analysis_tabs.addTab(eda_widget, "📊 EDA")
    
    def setup_plots_tab(self):
        """Setup the plots tab."""
        plots_widget = QWidget()
        plots_layout = QVBoxLayout(plots_widget)
        plots_layout.setContentsMargins(8, 8, 8, 8)
        
        # Plots title
        plots_title = QLabel("📈 Histograms")
        plots_title.setObjectName("tabTitle")
        plots_layout.addWidget(plots_title)
        
        # Scroll area for plots
        self.plots_scroll = QScrollArea()
        self.plots_scroll.setWidgetResizable(True)
        self.plots_scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        
        # Widget to contain plots
        self.plots_widget = QWidget()
        self.plots_layout = QVBoxLayout(self.plots_widget)
        self.plots_layout.setAlignment(Qt.AlignmentFlag.AlignTop)
        
        self.plots_scroll.setWidget(self.plots_widget)
        plots_layout.addWidget(self.plots_scroll)
        
        # Initial message
        no_plots_label = QLabel("Load data to see histograms...")
        no_plots_label.setObjectName("placeholderLabel")
        no_plots_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.plots_layout.addWidget(no_plots_label)
        
        self.analysis_tabs.addTab(plots_widget, "📊 Plots")
    
    def apply_styling(self):
        """Apply custom styling to the dataset tab."""
        self.setObjectName("datasetTab")
        
        style = """
        QWidget#datasetTab {
            background-color: #1e1e1e;
        }
        
        QLabel#panelTitle {
            color: #ffffff;
            font-size: 16px;
            font-weight: bold;
            margin-bottom: 8px;
            padding: 8px;
            background-color: #2d2d2d;
            border-radius: 4px;
            border-left: 4px solid #0078d7;
        }
        
        QLabel#tabTitle {
            color: #ffffff;
            font-size: 14px;
            font-weight: bold;
            margin-bottom: 8px;
        }
        
        QLabel#infoLabel {
            color: #b3b3b3;
            font-size: 12px;
            padding: 4px;
            background-color: #2d2d2d;
            border-radius: 4px;
        }
        
        QLabel#placeholderLabel {
            color: #888888;
            font-style: italic;
            font-size: 14px;
            padding: 20px;
        }
        
        QTextEdit#edaText {
            background-color: #2d2d2d;
            border: 1px solid #404040;
            border-radius: 4px;
            color: #ffffff;
            selection-background-color: #0078d7;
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
            border: 1px solid #404040;
            border-radius: 4px;
            background-color: #1e1e1e;
        }
        """
        
        self.setStyleSheet(style)
    
    def update_data_preview(self, df: pd.DataFrame):
        """Update the data table with preview data."""
        if df is None or df.empty:
            self.table_info_label.setText("No data to display")
            return
        
        # Limit preview to first 100 rows for performance
        preview_df = df.head(100)
        
        # Setup table
        self.data_table.setRowCount(preview_df.shape[0])
        self.data_table.setColumnCount(preview_df.shape[1])
        self.data_table.setHorizontalHeaderLabels(preview_df.columns.tolist())
        
        # Populate table data
        for i, row in enumerate(preview_df.itertuples(index=False)):
            for j, value in enumerate(row):
                item = QTableWidgetItem(str(value))
                self.data_table.setItem(i, j, item)
        
        # Auto-resize columns (with limits)
        self.data_table.resizeColumnsToContents()
        header = self.data_table.horizontalHeader()
        header.setStretchLastSection(True)
        
        # Set reasonable column width limits
        for i in range(self.data_table.columnCount()):
            width = self.data_table.columnWidth(i)
            if width > 150:  # Reduced max width for smaller screens
                self.data_table.setColumnWidth(i, 150)
            elif width < 60:
                self.data_table.setColumnWidth(i, 60)
        
        # Update info label
        total_rows = len(df)
        showing_rows = min(100, total_rows)
        self.table_info_label.setText(
            f"Showing {showing_rows:,} of {total_rows:,} rows"
        )
    
    def update_eda_summary(self, eda_text: str):
        """Update the EDA summary display."""
        if eda_text:
            self.eda_text.setText(eda_text)
        else:
            self.eda_text.setText("No EDA summary available")
    
    def update_plots(self, plot_data: Dict[str, Any]):
        """Update the histogram plots."""
        # Clear existing plots
        self._clear_plots()
        
        if not plot_data:
            no_plots_label = QLabel("No numeric columns to plot")
            no_plots_label.setObjectName("placeholderLabel")
            no_plots_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            self.plots_layout.addWidget(no_plots_label)
            return
        
        # Create histogram plots
        for column, data in plot_data.items():
            if isinstance(data, dict) and 'data' in data:
                self._create_histogram(column, data['data'], data.get('title', column))
            elif isinstance(data, list):
                self._create_histogram(column, data, f'Distribution of {column}')
    
    def _clear_plots(self):
        """Clear all existing plots."""
        while self.plots_layout.count():
            child = self.plots_layout.takeAt(0)
            if child.widget():
                child.widget().setParent(None)
    
    def _create_histogram(self, column: str, data: list, title: str):
        """Create a histogram plot for the given data."""
        try:
            # Create matplotlib figure with smaller size for better fit
            fig = Figure(figsize=(5, 3), dpi=80, facecolor='#1e1e1e')
            canvas = FigureCanvas(fig)
            
            # Create subplot
            ax = fig.add_subplot(111, facecolor='#2d2d2d')
            
            # Plot histogram
            ax.hist(data, bins='auto', color='#0078d7', alpha=0.7, edgecolor='#40a9ff')
            ax.set_title(title, color='#ffffff', fontsize=10, pad=8)
            ax.set_xlabel(column, color='#b3b3b3', fontsize=9)
            ax.set_ylabel('Frequency', color='#b3b3b3', fontsize=9)
            
            # Style the plot
            ax.tick_params(colors='#b3b3b3', labelsize=7)
            ax.spines['bottom'].set_color('#404040')
            ax.spines['top'].set_color('#404040')
            ax.spines['right'].set_color('#404040')
            ax.spines['left'].set_color('#404040')
            ax.grid(True, alpha=0.3, color='#404040')
            
            # Tight layout
            fig.tight_layout(pad=1.0)
            
            # Add to layout
            self.plots_layout.addWidget(canvas)
            
        except Exception as e:
            # If plotting fails, show error message
            error_label = QLabel(f"Error plotting {column}: {str(e)}")
            error_label.setObjectName("placeholderLabel")
            error_label.setStyleSheet("color: #f44336;")
            self.plots_layout.addWidget(error_label)
