"""
DataWizrd v2.0 - Query Tab Component

This module contains the natural language query interface for exploring data
using plain English questions.

Features:
- Natural language input field
- Query suggestions and examples
- Dynamic result visualization
- Query history
- Smart query parsing and execution
"""

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QTextEdit, QPushButton,
    QLabel, QScrollArea, QFrame, QListWidget, QListWidgetItem,
    QSplitter, QTabWidget
)
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QFont
from typing import List, Dict, Any

from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure
import matplotlib.pyplot as plt

# Set matplotlib style for dark theme
plt.style.use('dark_background')


class QuerySuggestionCard(QWidget):
    """A card widget for displaying query suggestions."""
    
    # Signal emitted when suggestion is clicked
    suggestion_clicked = pyqtSignal(str)
    
    def __init__(self, title: str, query: str, description: str):
        """Initialize a query suggestion card."""
        super().__init__()
        self.query = query
        self.setup_ui(title, query, description)
        self.apply_styling()
    
    def setup_ui(self, title: str, query: str, description: str):
        """Setup the suggestion card UI."""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(12, 12, 12, 12)
        layout.setSpacing(6)
        
        # Title
        title_label = QLabel(title)
        title_label.setObjectName("suggestionTitle")
        layout.addWidget(title_label)
        
        # Query example
        query_label = QLabel(f'"{query}"')
        query_label.setObjectName("suggestionQuery")
        query_label.setWordWrap(True)
        layout.addWidget(query_label)
        
        # Description
        desc_label = QLabel(description)
        desc_label.setObjectName("suggestionDescription")
        desc_label.setWordWrap(True)
        layout.addWidget(desc_label)
    
    def mousePressEvent(self, event):
        """Handle mouse click to select suggestion."""
        if event.button() == Qt.MouseButton.LeftButton:
            self.suggestion_clicked.emit(self.query)
        super().mousePressEvent(event)
    
    def apply_styling(self):
        """Apply styling to the suggestion card."""
        self.setObjectName("suggestionCard")
        
        style = """
        QWidget#suggestionCard {
            background-color: #2d2d2d;
            border: 1px solid #404040;
            border-radius: 6px;
            margin: 4px;
        }
        
        QWidget#suggestionCard:hover {
            background-color: #353535;
            border-color: #0078d7;
        }
        
        QLabel#suggestionTitle {
            color: #ffffff;
            font-size: 13px;
            font-weight: bold;
        }
        
        QLabel#suggestionQuery {
            color: #40a9ff;
            font-size: 12px;
            font-style: italic;
        }
        
        QLabel#suggestionDescription {
            color: #b3b3b3;
            font-size: 11px;
        }
        """
        
        self.setStyleSheet(style)


class QueryTab(QWidget):
    """
    Natural language query tab component for exploring data with plain English.
    
    Provides:
    - Natural language query input
    - Query suggestions and examples
    - Dynamic result visualization
    - Query history tracking
    """
    
    # Signal emitted when a query is requested
    query_requested = pyqtSignal(str)
    
    def __init__(self):
        """Initialize the query tab."""
        super().__init__()
        self.query_history: List[str] = []
        self.setup_ui()
        self.apply_styling()
    
    def setup_ui(self):
        """Setup the query tab user interface."""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(16)
        
        # Tab title
        title = QLabel("🔍 Natural Language Data Query")
        title.setObjectName("tabTitle")
        layout.addWidget(title)
        
        # Create main splitter
        main_splitter = QSplitter(Qt.Orientation.Horizontal)
        layout.addWidget(main_splitter)
        
        # Left panel: Query input and suggestions
        self.setup_query_panel(main_splitter)
        
        # Right panel: Results
        self.setup_results_panel(main_splitter)
        
        # Set splitter proportions
        main_splitter.setSizes([400, 600])
    
    def setup_query_panel(self, parent):
        """Setup the query input panel."""
        query_widget = QWidget()
        query_layout = QVBoxLayout(query_widget)
        query_layout.setContentsMargins(0, 0, 8, 0)
        
        # Query input section
        self.setup_query_input(query_layout)
        
        # Suggestions section
        self.setup_suggestions(query_layout)
        
        # History section
        self.setup_history(query_layout)
        
        parent.addWidget(query_widget)
    
    def setup_query_input(self, parent_layout):
        """Setup the query input section."""
        # Input label
        input_label = QLabel("💬 Ask your data a question:")
        input_label.setObjectName("sectionLabel")
        parent_layout.addWidget(input_label)
        
        # Query text input
        self.query_input = QTextEdit()
        self.query_input.setObjectName("queryInput")
        self.query_input.setPlaceholderText(
            "Type your question in plain English...\n\n"
            "Examples:\n"
            "• Show me the distribution of sales\n"
            "• What is the correlation between age and income?\n"
            "• Compare revenue by region"
        )
        self.query_input.setFixedHeight(120)
        parent_layout.addWidget(self.query_input)
        
        # Query button
        button_layout = QHBoxLayout()
        
        self.query_button = QPushButton("🔍 Ask Question")
        self.query_button.setObjectName("queryButton")
        self.query_button.clicked.connect(self._execute_query)
        
        self.clear_button = QPushButton("🗑️ Clear")
        self.clear_button.setObjectName("clearButton")
        self.clear_button.clicked.connect(self._clear_query)
        
        button_layout.addWidget(self.query_button)
        button_layout.addWidget(self.clear_button)
        button_layout.addStretch()
        
        parent_layout.addLayout(button_layout)
    
    def setup_suggestions(self, parent_layout):
        """Setup the query suggestions section."""
        # Suggestions label
        suggestions_label = QLabel("💡 Try these examples:")
        suggestions_label.setObjectName("sectionLabel")
        parent_layout.addWidget(suggestions_label)
        
        # Suggestions scroll area
        suggestions_scroll = QScrollArea()
        suggestions_scroll.setWidgetResizable(True)
        suggestions_scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        suggestions_scroll.setFixedHeight(200)
        
        suggestions_widget = QWidget()
        self.suggestions_layout = QVBoxLayout(suggestions_widget)
        self.suggestions_layout.setAlignment(Qt.AlignmentFlag.AlignTop)
        
        # Create example suggestions
        self._create_example_suggestions()
        
        suggestions_scroll.setWidget(suggestions_widget)
        parent_layout.addWidget(suggestions_scroll)
    
    def setup_history(self, parent_layout):
        """Setup the query history section."""
        # History label
        history_label = QLabel("📝 Recent Queries:")
        history_label.setObjectName("sectionLabel")
        parent_layout.addWidget(history_label)
        
        # History list
        self.history_list = QListWidget()
        self.history_list.setObjectName("historyList")
        self.history_list.setFixedHeight(120)
        self.history_list.itemClicked.connect(self._select_from_history)
        parent_layout.addWidget(self.history_list)
        
        # Add placeholder
        self._update_history_display()
    
    def setup_results_panel(self, parent):
        """Setup the results display panel."""
        results_widget = QWidget()
        results_layout = QVBoxLayout(results_widget)
        results_layout.setContentsMargins(8, 0, 0, 0)
        
        # Results label
        results_label = QLabel("📊 Query Results")
        results_label.setObjectName("resultsLabel")
        results_layout.addWidget(results_label)
        
        # Results tabs
        self.results_tabs = QTabWidget()
        results_layout.addWidget(self.results_tabs)
        
        # Setup result tabs
        self.setup_visualization_tab()
        self.setup_data_tab()
        self.setup_insights_tab()
        
        parent.addWidget(results_widget)
    
    def setup_visualization_tab(self):
        """Setup the visualization results tab."""
        viz_widget = QWidget()
        viz_layout = QVBoxLayout(viz_widget)
        viz_layout.setContentsMargins(8, 8, 8, 8)
        
        # Visualization container
        self.viz_scroll = QScrollArea()
        self.viz_scroll.setWidgetResizable(True)
        
        self.viz_widget = QWidget()
        self.viz_layout = QVBoxLayout(self.viz_widget)
        self.viz_layout.setAlignment(Qt.AlignmentFlag.AlignTop)
        
        # Placeholder
        self._create_results_placeholder("visualization")
        
        self.viz_scroll.setWidget(self.viz_widget)
        viz_layout.addWidget(self.viz_scroll)
        
        self.results_tabs.addTab(viz_widget, "📈 Visualization")
    
    def setup_data_tab(self):
        """Setup the data results tab."""
        data_widget = QWidget()
        data_layout = QVBoxLayout(data_widget)
        data_layout.setContentsMargins(8, 8, 8, 8)
        
        # Data display
        self.data_display = QTextEdit()
        self.data_display.setObjectName("dataDisplay")
        self.data_display.setReadOnly(True)
        self.data_display.setText("Ask a question to see data results...")
        
        data_layout.addWidget(self.data_display)
        
        self.results_tabs.addTab(data_widget, "📋 Data")
    
    def setup_insights_tab(self):
        """Setup the insights results tab."""
        insights_widget = QWidget()
        insights_layout = QVBoxLayout(insights_widget)
        insights_layout.setContentsMargins(8, 8, 8, 8)
        
        # Insights display
        self.insights_display = QTextEdit()
        self.insights_display.setObjectName("insightsDisplay")
        self.insights_display.setReadOnly(True)
        self.insights_display.setText("Ask a question to see AI-generated insights...")
        
        insights_layout.addWidget(self.insights_display)
        
        self.results_tabs.addTab(insights_widget, "🧠 Insights")
    
    def apply_styling(self):
        """Apply custom styling to the query tab."""
        self.setObjectName("queryTab")
        
        style = """
        QWidget#queryTab {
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
        
        QLabel#sectionLabel {
            color: #ffffff;
            font-size: 14px;
            font-weight: bold;
            margin: 12px 0px 8px 0px;
        }
        
        QLabel#resultsLabel {
            color: #ffffff;
            font-size: 16px;
            font-weight: bold;
            margin-bottom: 8px;
            padding: 8px;
            background-color: #383838;
            border-radius: 4px;
        }
        
        QTextEdit#queryInput {
            background-color: #2d2d2d;
            border: 2px solid #404040;
            border-radius: 6px;
            color: #ffffff;
            font-size: 13px;
            padding: 12px;
            selection-background-color: #0078d7;
        }
        
        QTextEdit#queryInput:focus {
            border-color: #0078d7;
        }
        
        QTextEdit#dataDisplay, QTextEdit#insightsDisplay {
            background-color: #2d2d2d;
            border: 1px solid #404040;
            border-radius: 4px;
            color: #ffffff;
            font-family: 'Consolas', 'Courier New', monospace;
            font-size: 12px;
            selection-background-color: #0078d7;
        }
        
        QPushButton#queryButton {
            background-color: #0078d7;
            color: white;
            border: none;
            padding: 10px 20px;
            border-radius: 6px;
            font-weight: 500;
            font-size: 13px;
        }
        
        QPushButton#queryButton:hover {
            background-color: #106ebe;
        }
        
        QPushButton#clearButton {
            background-color: #383838;
            color: white;
            border: 1px solid #555555;
            padding: 10px 20px;
            border-radius: 6px;
            font-size: 13px;
        }
        
        QPushButton#clearButton:hover {
            background-color: #4a4a4a;
            border-color: #0078d7;
        }
        
        QListWidget#historyList {
            background-color: #2d2d2d;
            border: 1px solid #404040;
            border-radius: 4px;
            color: #ffffff;
            selection-background-color: #0078d7;
        }
        
        QListWidget#historyList::item {
            padding: 8px;
            border-bottom: 1px solid #404040;
        }
        
        QListWidget#historyList::item:hover {
            background-color: #383838;
        }
        
        QListWidget#historyList::item:selected {
            background-color: #0078d7;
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
    
    def _create_example_suggestions(self):
        """Create example query suggestions."""
        suggestions = [
            {
                "title": "Data Overview",
                "query": "show me the basic statistics of the dataset",
                "description": "Get a summary of your data including row count, column types, and basic stats"
            },
            {
                "title": "Distribution Analysis",
                "query": "show the distribution of [column_name]",
                "description": "Create a histogram or bar chart showing the distribution of values"
            },
            {
                "title": "Correlation Analysis",
                "query": "what is the correlation between [col1] and [col2]?",
                "description": "Analyze the relationship between two numeric variables"
            },
            {
                "title": "Comparison Analysis",
                "query": "compare [column] by [category]",
                "description": "Compare values across different categories or groups"
            },
            {
                "title": "Missing Data Check",
                "query": "show me columns with missing values",
                "description": "Identify and visualize missing data patterns"
            },
            {
                "title": "Top Values",
                "query": "show me the top 10 values in [column]",
                "description": "Find the most frequent or highest values in a column"
            }
        ]
        
        for suggestion in suggestions:
            card = QuerySuggestionCard(
                suggestion["title"],
                suggestion["query"],
                suggestion["description"]
            )
            card.suggestion_clicked.connect(self._use_suggestion)
            self.suggestions_layout.addWidget(card)
    
    def _create_results_placeholder(self, result_type: str):
        """Create placeholder for results."""
        placeholder = QLabel(f"Ask a question to see {result_type} results")
        placeholder.setObjectName("placeholderLabel")
        placeholder.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.viz_layout.addWidget(placeholder)
    
    def _execute_query(self):
        """Execute the current query."""
        query_text = self.query_input.toPlainText().strip()
        
        if not query_text:
            return
        
        # Add to history
        if query_text not in self.query_history:
            self.query_history.append(query_text)
            self._update_history_display()
        
        # Emit query signal
        self.query_requested.emit(query_text)
        
        # For now, show a mock response
        self._show_mock_results(query_text)
    
    def _clear_query(self):
        """Clear the query input."""
        self.query_input.clear()
    
    def _use_suggestion(self, query: str):
        """Use a suggested query."""
        self.query_input.setText(query)
    
    def _select_from_history(self, item: QListWidgetItem):
        """Select a query from history."""
        self.query_input.setText(item.text())
    
    def _update_history_display(self):
        """Update the history list display."""
        self.history_list.clear()
        
        if not self.query_history:
            item = QListWidgetItem("No queries yet...")
            item.setFlags(Qt.ItemFlag.NoItemFlags)  # Make it non-selectable
            self.history_list.addItem(item)
        else:
            # Show most recent queries first
            for query in reversed(self.query_history[-10:]):  # Last 10 queries
                self.history_list.addItem(query)
    
    def _show_mock_results(self, query: str):
        """Show mock results for the query (placeholder implementation)."""
        # Clear existing visualization
        self._clear_visualization()
        
        # Mock data response
        self.data_display.setText(
            f"Query: {query}\n\n"
            f"Results:\n"
            f"This is a placeholder for query results.\n"
            f"In the full implementation, this would show:\n"
            f"• Filtered data based on your query\n"
            f"• Statistical summaries\n"
            f"• Generated data tables"
        )
        
        # Mock insights
        self.insights_display.setText(
            f"AI Insights for: {query}\n\n"
            f"🔍 Query Analysis:\n"
            f"The system identified this as a data exploration query.\n\n"
            f"📊 Suggested Actions:\n"
            f"• Consider filtering the data for better focus\n"
            f"• Look for patterns or outliers\n"
            f"• Compare with other variables\n\n"
            f"💡 Next Steps:\n"
            f"Based on this analysis, you might want to explore:\n"
            f"• Related variables\n"
            f"• Temporal patterns\n"
            f"• Segmentation analysis"
        )
        
        # Create a simple mock visualization
        self._create_mock_visualization(query)
        
        # Switch to visualization tab
        self.results_tabs.setCurrentIndex(0)
    
    def _clear_visualization(self):
        """Clear existing visualizations."""
        while self.viz_layout.count():
            child = self.viz_layout.takeAt(0)
            if child.widget():
                child.widget().setParent(None)
    
    def _create_mock_visualization(self, query: str):
        """Create a mock visualization."""
        try:
            fig = Figure(figsize=(8, 6), dpi=80, facecolor='#1e1e1e')
            canvas = FigureCanvas(fig)
            
            ax = fig.add_subplot(111, facecolor='#2d2d2d')
            
            # Create a simple sample plot
            import numpy as np
            x = np.random.normal(0, 1, 100)
            y = np.random.normal(0, 1, 100)
            
            ax.scatter(x, y, color='#0078d7', alpha=0.6)
            ax.set_title(f'Sample Visualization for: "{query}"', color='#ffffff', fontsize=14, pad=20)
            ax.set_xlabel('Sample X Data', color='#b3b3b3')
            ax.set_ylabel('Sample Y Data', color='#b3b3b3')
            
            # Style the plot
            ax.tick_params(colors='#b3b3b3')
            for spine in ax.spines.values():
                spine.set_color('#404040')
            ax.grid(True, alpha=0.3, color='#404040')
            
            fig.tight_layout()
            
            self.viz_layout.addWidget(canvas)
            
        except Exception as e:
            error_label = QLabel(f"Error creating visualization: {str(e)}")
            error_label.setObjectName("placeholderLabel")
            error_label.setStyleSheet("color: #f44336;")
            self.viz_layout.addWidget(error_label)
