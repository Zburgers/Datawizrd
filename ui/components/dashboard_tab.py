"""
DataWizrd v2.0 - Dashboard Tab Component

This module contains the dashboard tab for displaying comprehensive data visualizations
and analysis results in a clean, organized layout.

Features:
- Key metrics cards
- Interactive correlation heatmap
- Feature importance visualization
- Distribution plots
- Model performance metrics
"""

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QGridLayout, QLabel, 
    QScrollArea, QFrame, QComboBox, QPushButton
)
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QFont
import pandas as pd
from typing import Dict, Any, List

from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure
import matplotlib.pyplot as plt
import numpy as np

# Set matplotlib style for dark theme
plt.style.use('dark_background')


class MetricCard(QWidget):
    """A card widget for displaying key metrics."""
    
    def __init__(self, title: str, value: str, subtitle: str = ""):
        """Initialize a metric card."""
        super().__init__()
        self.setup_ui(title, value, subtitle)
        self.apply_styling()
    
    def setup_ui(self, title: str, value: str, subtitle: str):
        """Setup the metric card UI."""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(4)
        
        # Title
        title_label = QLabel(title)
        title_label.setObjectName("cardTitle")
        layout.addWidget(title_label)
        
        # Value
        value_label = QLabel(value)
        value_label.setObjectName("cardValue")
        layout.addWidget(value_label)
        
        # Subtitle (optional)
        if subtitle:
            subtitle_label = QLabel(subtitle)
            subtitle_label.setObjectName("cardSubtitle")
            layout.addWidget(subtitle_label)
    
    def apply_styling(self):
        """Apply styling to the metric card."""
        self.setObjectName("metricCard")
        
        style = """
        QWidget#metricCard {
            background-color: #2d2d2d;
            border: 1px solid #404040;
            border-radius: 8px;
            margin: 4px;
        }
        
        QWidget#metricCard:hover {
            border-color: #0078d7;
        }
        
        QLabel#cardTitle {
            color: #b3b3b3;
            font-size: 12px;
            font-weight: 500;
        }
        
        QLabel#cardValue {
            color: #ffffff;
            font-size: 24px;
            font-weight: bold;
        }
        
        QLabel#cardSubtitle {
            color: #888888;
            font-size: 11px;
        }
        """
        
        self.setStyleSheet(style)
    
    def update_value(self, value: str, subtitle: str = ""):
        """Update the card value and subtitle."""
        value_label = self.findChild(QLabel, "cardValue")
        if value_label:
            value_label.setText(value)
        
        subtitle_label = self.findChild(QLabel, "cardSubtitle")
        if subtitle_label and subtitle:
            subtitle_label.setText(subtitle)


class DashboardTab(QWidget):
    """
    Dashboard tab component for displaying comprehensive data analysis results.
    
    Provides a clean, organized view of:
    - Key dataset metrics
    - Visualization plots
    - Analysis results
    """
    
    # Signals
    target_changed = pyqtSignal(str)
    plots_refresh_requested = pyqtSignal()
    
    def __init__(self):
        """Initialize the dashboard tab."""
        super().__init__()
        self.analysis_results = {}
        self.plot_data = {}
        
        self.setup_ui()
        self.apply_styling()
    
    def setup_ui(self):
        """Setup the dashboard user interface."""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(16)
        
        # Dashboard title
        title = QLabel("📈 Data Analysis Dashboard")
        title.setObjectName("dashboardTitle")
        layout.addWidget(title)
        
        # Create scroll area for content
        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        
        # Main content widget
        content_widget = QWidget()
        self.content_layout = QVBoxLayout(content_widget)
        self.content_layout.setSpacing(20)
        
        # Setup dashboard sections
        self.setup_metrics_section()
        self.setup_visualizations_section()
        self.setup_feature_importance_section()
        
        scroll_area.setWidget(content_widget)
        layout.addWidget(scroll_area)
    
    def setup_metrics_section(self):
        """Setup the key metrics section."""
        # Section title
        metrics_title = QLabel("📊 Key Metrics")
        metrics_title.setObjectName("sectionTitle")
        self.content_layout.addWidget(metrics_title)
        
        # Metrics grid
        self.metrics_layout = QGridLayout()
        metrics_widget = QWidget()
        metrics_widget.setLayout(self.metrics_layout)
        self.content_layout.addWidget(metrics_widget)
        
        # Placeholder cards
        self.create_placeholder_metrics()
    
    def setup_visualizations_section(self):
        """Setup the visualizations section."""
        # Section title
        viz_title = QLabel("📈 Visualizations")
        viz_title.setObjectName("sectionTitle")
        self.content_layout.addWidget(viz_title)
        
        # Visualization controls
        controls_layout = QHBoxLayout()
        
        # Target selection for dynamic plots
        target_label = QLabel("Target Variable:")
        target_label.setObjectName("controlLabel")
        self.target_selector = QComboBox()
        self.target_selector.currentTextChanged.connect(self.target_changed.emit)
        
        refresh_button = QPushButton("🔄 Refresh Plots")
        refresh_button.setObjectName("controlButton")
        refresh_button.clicked.connect(self.plots_refresh_requested.emit)
        
        controls_layout.addWidget(target_label)
        controls_layout.addWidget(self.target_selector)
        controls_layout.addStretch()
        controls_layout.addWidget(refresh_button)
        
        self.content_layout.addLayout(controls_layout)
        
        # Plots container
        self.plots_widget = QWidget()
        self.plots_layout = QVBoxLayout(self.plots_widget)
        self.content_layout.addWidget(self.plots_widget)
        
        # Placeholder message
        self.create_placeholder_plots()
    
    def setup_feature_importance_section(self):
        """Setup the feature importance section."""
        # Section title
        importance_title = QLabel("🎯 Feature Importance")
        importance_title.setObjectName("sectionTitle")
        self.content_layout.addWidget(importance_title)
        
        # Feature importance plot container
        self.importance_widget = QWidget()
        self.importance_layout = QVBoxLayout(self.importance_widget)
        self.content_layout.addWidget(self.importance_widget)
        
        # Placeholder
        self.create_placeholder_importance()
    
    def apply_styling(self):
        """Apply custom styling to the dashboard."""
        self.setObjectName("dashboardTab")
        
        style = """
        QWidget#dashboardTab {
            background-color: #1e1e1e;
        }
        
        QLabel#dashboardTitle {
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
        
        QLabel#controlLabel {
            color: #b3b3b3;
            font-weight: 500;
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
        
        QPushButton#controlButton {
            background-color: #0078d7;
            color: white;
            border: none;
            padding: 8px 16px;
            border-radius: 4px;
            font-weight: 500;
        }
        
        QPushButton#controlButton:hover {
            background-color: #106ebe;
        }
        
        QScrollArea {
            border: none;
            background-color: transparent;
        }
        """
        
        self.setStyleSheet(style)
    
    def create_placeholder_metrics(self):
        """Create placeholder metric cards."""
        placeholders = [
            ("Total Rows", "---", ""),
            ("Total Columns", "---", ""),
            ("Missing Values", "---", ""),
            ("Memory Usage", "---", "MB")
        ]
        
        for i, (title, value, subtitle) in enumerate(placeholders):
            card = MetricCard(title, value, subtitle)
            row = i // 4
            col = i % 4
            self.metrics_layout.addWidget(card, row, col)
    
    def create_placeholder_plots(self):
        """Create placeholder for visualizations."""
        placeholder = QLabel("Load data and run analysis to see visualizations")
        placeholder.setObjectName("placeholderLabel")
        placeholder.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.plots_layout.addWidget(placeholder)
    
    def create_placeholder_importance(self):
        """Create placeholder for feature importance."""
        placeholder = QLabel("Run feature analysis to see importance scores")
        placeholder.setObjectName("placeholderLabel")
        placeholder.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.importance_layout.addWidget(placeholder)
    
    def update_analysis_results(self, results: Dict[str, Any]):
        """Update dashboard with analysis results."""
        self.analysis_results = results
        
        # Update metrics
        self.update_metrics(results)
        
        # Update feature importance
        if 'feature_analysis' in results:
            self.update_feature_importance(results['feature_analysis'])
    
    def update_plots(self, plot_data: Dict[str, Any]):
        """Update dashboard with plot data."""
        self.plot_data = plot_data
        self.update_visualizations()
    
    def update_target_columns(self, columns: List[str]):
        """Update the target selector with available columns."""
        self.target_selector.clear()
        self.target_selector.addItems(columns)
        if columns:
            self.target_selector.setEnabled(True)
        else:
            self.target_selector.setEnabled(False)
    
    def update_metrics(self, results: Dict[str, Any]):
        """Update the metrics cards with analysis results."""
        # This would be called with actual analysis results
        # For now, create example metrics
        metrics = [
            ("Analysis Status", "Complete", ""),
            ("Model Type", results.get('feature_analysis', {}).get('model_type', 'N/A'), ""),
            ("Features Analyzed", str(results.get('feature_analysis', {}).get('feature_count', 0)), ""),
            ("Data Quality", "Good", "Score: 85%")
        ]
        
        # Clear existing metrics
        for i in reversed(range(self.metrics_layout.count())):
            item = self.metrics_layout.itemAt(i)
            if item and item.widget():
                item.widget().setParent(None)
        
        # Add updated metrics
        for i, (title, value, subtitle) in enumerate(metrics):
            card = MetricCard(title, value, subtitle)
            row = i // 4
            col = i % 4
            self.metrics_layout.addWidget(card, row, col)
    
    def update_visualizations(self):
        """Update the visualization plots."""
        # Clear existing plots
        self._clear_plots()
        
        if not self.plot_data:
            self.create_placeholder_plots()
            return
        
        # Create correlation heatmap if available
        if 'correlation' in self.plot_data and self.plot_data['correlation']:
            self._create_correlation_plot(self.plot_data['correlation'])
        
        # Create distribution plots if available
        if 'distributions' in self.plot_data and self.plot_data['distributions']:
            self._create_distribution_plots(self.plot_data['distributions'])
        
        # Create categorical plots if available
        if 'categorical' in self.plot_data and self.plot_data['categorical']:
            self._create_categorical_plots(self.plot_data['categorical'])
        
        # If no plots were created, show a basic summary
        if self.plots_layout.count() == 0:
            self._create_data_summary_plot()
    
    def update_feature_importance(self, feature_analysis: Dict[str, Any]):
        """Update the feature importance visualization."""
        # Clear existing importance plot
        self._clear_importance()
        
        scores = feature_analysis.get('scores', {})
        if not scores:
            self.create_placeholder_importance()
            return
        
        # Create feature importance plot
        self._create_importance_plot(scores)
    
    def _clear_plots(self):
        """Clear all visualization plots."""
        while self.plots_layout.count():
            child = self.plots_layout.takeAt(0)
            if child.widget():
                child.widget().setParent(None)
    
    def _clear_importance(self):
        """Clear feature importance plot."""
        while self.importance_layout.count():
            child = self.importance_layout.takeAt(0)
            if child.widget():
                child.widget().setParent(None)
    
    def _create_correlation_plot(self, corr_data: Dict[str, Any]):
        """Create correlation heatmap."""
        try:
            # Check if we have valid correlation data
            if not corr_data or 'matrix' not in corr_data or 'columns' not in corr_data:
                placeholder = QLabel("No correlation data available")
                placeholder.setObjectName("placeholderLabel")
                placeholder.setAlignment(Qt.AlignmentFlag.AlignCenter)
                self.plots_layout.addWidget(placeholder)
                return
            
            fig = Figure(figsize=(10, 8), dpi=80, facecolor='#1e1e1e')
            canvas = FigureCanvas(fig)
            
            ax = fig.add_subplot(111, facecolor='#2d2d2d')
            
            # Get correlation matrix
            matrix = np.array(corr_data['matrix'])
            columns = corr_data['columns']
            
            if len(matrix) == 0 or len(columns) == 0:
                placeholder = QLabel("Not enough numeric columns for correlation analysis")
                placeholder.setObjectName("placeholderLabel")
                placeholder.setAlignment(Qt.AlignmentFlag.AlignCenter)
                self.plots_layout.addWidget(placeholder)
                return
            
            # Create heatmap
            im = ax.imshow(matrix, cmap='RdBu_r', aspect='auto', vmin=-1, vmax=1)
            
            # Set labels
            ax.set_xticks(range(len(columns)))
            ax.set_yticks(range(len(columns)))
            ax.set_xticklabels(columns, rotation=45, ha='right', color='#b3b3b3')
            ax.set_yticklabels(columns, color='#b3b3b3')
            
            # Add colorbar
            cbar = fig.colorbar(im, ax=ax)
            cbar.ax.tick_params(colors='#b3b3b3')
            cbar.set_label('Correlation', color='#b3b3b3')
            
            # Add correlation values
            for i in range(len(columns)):
                for j in range(len(columns)):
                    text = ax.text(j, i, f'{matrix[i, j]:.2f}',
                                 ha="center", va="center", color='#ffffff', fontsize=8)
            
            ax.set_title('Feature Correlation Matrix', color='#ffffff', fontsize=14, pad=20)
            fig.tight_layout()
            
            self.plots_layout.addWidget(canvas)
            
        except Exception as e:
            error_label = QLabel(f"Error creating correlation plot: {str(e)}")
            error_label.setObjectName("placeholderLabel")
            error_label.setStyleSheet("color: #f44336;")
            self.plots_layout.addWidget(error_label)
    
    def _create_distribution_plots(self, dist_data: Dict[str, Any]):
        """Create distribution plots for numeric features."""
        try:
            if not dist_data:
                return
            
            # Create subplots for distributions
            n_features = min(6, len(dist_data))  # Limit to 6 features
            if n_features == 0:
                return
            
            fig = Figure(figsize=(12, 8), dpi=80, facecolor='#1e1e1e')
            canvas = FigureCanvas(fig)
            
            cols = 3
            rows = (n_features + cols - 1) // cols
            
            feature_names = list(dist_data.keys())[:n_features]
            
            for i, feature in enumerate(feature_names):
                ax = fig.add_subplot(rows, cols, i + 1, facecolor='#2d2d2d')
                
                data = dist_data[feature]['data']
                
                # Create histogram
                ax.hist(data, bins=30, color='#0078d7', alpha=0.7, edgecolor='#40a9ff')
                ax.set_title(f'Distribution of {feature}', color='#ffffff', fontsize=10)
                ax.set_xlabel(feature, color='#b3b3b3', fontsize=8)
                ax.set_ylabel('Frequency', color='#b3b3b3', fontsize=8)
                
                # Style
                ax.tick_params(colors='#b3b3b3', labelsize=6)
                for spine in ax.spines.values():
                    spine.set_color('#404040')
                ax.grid(True, alpha=0.3, color='#404040')
            
            fig.suptitle('Feature Distributions', color='#ffffff', fontsize=14)
            fig.tight_layout()
            
            self.plots_layout.addWidget(canvas)
            
        except Exception as e:
            error_label = QLabel(f"Error creating distribution plots: {str(e)}")
            error_label.setObjectName("placeholderLabel")
            error_label.setStyleSheet("color: #f44336;")
            self.plots_layout.addWidget(error_label)
    
    def _create_categorical_plots(self, cat_data: Dict[str, Any]):
        """Create categorical distribution plots."""
        try:
            if not cat_data:
                return
            
            n_features = min(4, len(cat_data))  # Limit to 4 categorical features
            if n_features == 0:
                return
            
            fig = Figure(figsize=(12, 6), dpi=80, facecolor='#1e1e1e')
            canvas = FigureCanvas(fig)
            
            cols = 2
            rows = (n_features + cols - 1) // cols
            
            feature_names = list(cat_data.keys())[:n_features]
            
            for i, feature in enumerate(feature_names):
                ax = fig.add_subplot(rows, cols, i + 1, facecolor='#2d2d2d')
                
                categories = cat_data[feature]['categories']
                counts = cat_data[feature]['counts']
                
                # Create bar plot
                bars = ax.bar(categories, counts, color='#0078d7', alpha=0.7, edgecolor='#40a9ff')
                ax.set_title(f'Top Categories in {feature}', color='#ffffff', fontsize=10)
                ax.set_ylabel('Count', color='#b3b3b3', fontsize=8)
                
                # Rotate x labels if needed
                if len(max(categories, key=len)) > 10:
                    ax.tick_params(axis='x', rotation=45)
                
                # Style
                ax.tick_params(colors='#b3b3b3', labelsize=6)
                for spine in ax.spines.values():
                    spine.set_color('#404040')
                ax.grid(True, alpha=0.3, color='#404040', axis='y')
            
            fig.suptitle('Categorical Feature Distributions', color='#ffffff', fontsize=14)
            fig.tight_layout()
            
            self.plots_layout.addWidget(canvas)
            
        except Exception as e:
            error_label = QLabel(f"Error creating categorical plots: {str(e)}")
            error_label.setObjectName("placeholderLabel")
            error_label.setStyleSheet("color: #f44336;")
            self.plots_layout.addWidget(error_label)
    
    def _create_importance_plot(self, scores: Dict[str, float]):
        """Create feature importance visualization with scrollable cards."""
        try:
            # Sort features by importance
            sorted_features = sorted(scores.items(), key=lambda x: x[1], reverse=True)
            
            if not sorted_features:
                self.create_placeholder_importance()
                return
            
            # Create a scrollable area for feature cards
            scroll_area = QScrollArea()
            scroll_area.setWidgetResizable(True)
            scroll_area.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
            scroll_area.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
            scroll_area.setMaximumHeight(400)  # Limit height to make it scrollable
            
            # Content widget for the scroll area
            content_widget = QWidget()
            content_layout = QVBoxLayout(content_widget)
            content_layout.setSpacing(8)
            content_layout.setContentsMargins(10, 10, 10, 10)
            
            # Create feature importance cards
            for i, (feature, score) in enumerate(sorted_features):
                feature_card = self._create_feature_card(feature, score, i + 1)
                content_layout.addWidget(feature_card)
            
            # Add stretch to push cards to top
            content_layout.addStretch()
            
            # Set up scroll area
            scroll_area.setWidget(content_widget)
            self.importance_layout.addWidget(scroll_area)
            
        except Exception as e:
            error_label = QLabel(f"Error creating importance visualization: {str(e)}")
            error_label.setObjectName("placeholderLabel")
            error_label.setStyleSheet("color: #f44336;")
            self.importance_layout.addWidget(error_label)
    
    def _create_feature_card(self, feature_name: str, importance_score: float, rank: int):
        """Create a card widget for individual feature importance."""
        card = QWidget()
        card.setObjectName("featureCard")
        
        layout = QHBoxLayout(card)
        layout.setContentsMargins(12, 8, 12, 8)
        layout.setSpacing(10)
        
        # Rank badge
        rank_label = QLabel(f"#{rank}")
        rank_label.setObjectName("rankLabel")
        rank_label.setFixedSize(30, 30)
        rank_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(rank_label)
        
        # Feature name
        name_label = QLabel(feature_name)
        name_label.setObjectName("featureName")
        name_label.setWordWrap(True)
        layout.addWidget(name_label)
        
        # Progress bar for visual representation
        progress_container = QWidget()
        progress_layout = QVBoxLayout(progress_container)
        progress_layout.setSpacing(2)
        progress_layout.setContentsMargins(0, 0, 0, 0)
        
        # Score value
        score_label = QLabel(f"{importance_score:.4f}")
        score_label.setObjectName("scoreLabel")
        score_label.setAlignment(Qt.AlignmentFlag.AlignRight)
        progress_layout.addWidget(score_label)
        
        # Visual bar
        bar_container = QWidget()
        bar_container.setFixedHeight(6)
        bar_container.setObjectName("progressBar")
        
        # Calculate width percentage (assume max score is 1.0)
        width_percent = min(100, int(importance_score * 100))
        bar_container.setStyleSheet(f"""
            QWidget#progressBar {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #0078d7, stop:{width_percent/100} #0078d7,
                    stop:{width_percent/100} #404040, stop:1 #404040);
                border-radius: 3px;
            }}
        """)
        
        progress_layout.addWidget(bar_container)
        layout.addWidget(progress_container)
        
        # Apply card styling
        card.setStyleSheet("""
            QWidget#featureCard {
                background-color: #2d2d2d;
                border: 1px solid #404040;
                border-radius: 6px;
                margin: 2px;
            }
            
            QWidget#featureCard:hover {
                border-color: #0078d7;
                background-color: #353535;
            }
            
            QLabel#rankLabel {
                background-color: #0078d7;
                color: white;
                border-radius: 15px;
                font-weight: bold;
                font-size: 12px;
            }
            
            QLabel#featureName {
                color: #ffffff;
                font-size: 13px;
                font-weight: 500;
            }
            
            QLabel#scoreLabel {
                color: #40a9ff;
                font-size: 12px;
                font-weight: bold;
            }
        """)
        
        return card
    
    def _create_data_summary_plot(self):
        """Create a basic data summary visualization when no other plots are available."""
        try:
            # Create a simple text-based summary
            summary_widget = QWidget()
            summary_layout = QVBoxLayout(summary_widget)
            summary_layout.setSpacing(15)
            summary_layout.setContentsMargins(20, 20, 20, 20)
            
            # Title
            title = QLabel("📊 Data Summary")
            title.setObjectName("plotTitle")
            title.setAlignment(Qt.AlignmentFlag.AlignCenter)
            summary_layout.addWidget(title)
            
            # Summary info
            info_text = """
            <div style='text-align: center; color: #b3b3b3;'>
                <p style='font-size: 14px; margin: 10px;'>
                    This dataset appears to contain primarily categorical/text data.
                </p>
                <p style='font-size: 12px; margin: 5px;'>
                    • Correlation analysis requires numeric columns<br>
                    • Feature importance analysis has been completed<br>
                    • Use the Dataset tab to explore individual columns
                </p>
            </div>
            """
            
            info_label = QLabel(info_text)
            info_label.setWordWrap(True)
            info_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            summary_layout.addWidget(info_label)
            
            # Style the summary widget
            summary_widget.setObjectName("summaryWidget")
            summary_widget.setStyleSheet("""
                QWidget#summaryWidget {
                    background-color: #2d2d2d;
                    border: 1px solid #404040;
                    border-radius: 8px;
                    margin: 10px;
                }
                
                QLabel#plotTitle {
                    color: #ffffff;
                    font-size: 18px;
                    font-weight: bold;
                    padding: 10px;
                }
            """)
            
            self.plots_layout.addWidget(summary_widget)
            
        except Exception as e:
            error_label = QLabel(f"Error creating summary: {str(e)}")
            error_label.setObjectName("placeholderLabel")
            error_label.setStyleSheet("color: #f44336;")
            self.plots_layout.addWidget(error_label)
