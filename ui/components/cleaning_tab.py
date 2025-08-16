"""
DataWizrd v2.0 - Cleaning Assistant Tab Component

This module contains the cleaning assistant tab for displaying data quality issues
and providing one-click cleaning solutions.

Features:
- Automatic data quality issue detection
- Categorized cleaning suggestions
- One-click fix application
- Progress tracking for cleaning actions
- Before/after preview of changes
"""

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QScrollArea, QLabel, 
    QPushButton, QFrame, QProgressBar, QTabWidget, QTextEdit,
    QCheckBox, QButtonGroup
)
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QFont
from typing import Dict, Any, List


class CleaningIssueCard(QWidget):
    """A card widget for displaying a data quality issue with suggested fixes."""
    
    # Signal emitted when a cleaning action is requested
    action_requested = pyqtSignal(dict)
    
    def __init__(self, issue_data: Dict[str, Any]):
        """Initialize a cleaning issue card."""
        super().__init__()
        self.issue_data = issue_data
        self.setup_ui()
        self.apply_styling()
    
    def setup_ui(self):
        """Setup the issue card UI."""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(12)
        
        # Header with severity and column
        header_layout = QHBoxLayout()
        
        # Severity indicator
        severity = self.issue_data.get('severity', 'low')
        severity_icon = self._get_severity_icon(severity)
        severity_label = QLabel(severity_icon)
        severity_label.setObjectName("severityIcon")
        header_layout.addWidget(severity_label)
        
        # Column name
        column = self.issue_data.get('column', 'Unknown')
        column_label = QLabel(column)
        column_label.setObjectName("columnLabel")
        header_layout.addWidget(column_label)
        
        header_layout.addStretch()
        
        # Severity text
        severity_text = QLabel(severity.upper())
        severity_text.setObjectName(f"severity{severity.capitalize()}")
        header_layout.addWidget(severity_text)
        
        layout.addLayout(header_layout)
        
        # Issue description
        issue_text = self.issue_data.get('issue', 'Unknown issue')
        issue_label = QLabel(issue_text)
        issue_label.setObjectName("issueDescription")
        issue_label.setWordWrap(True)
        layout.addWidget(issue_label)
        
        # Suggestions
        suggestions = self.issue_data.get('suggestions', [])
        if suggestions:
            suggestions_label = QLabel("💡 Suggested Actions:")
            suggestions_label.setObjectName("suggestionsTitle")
            layout.addWidget(suggestions_label)
            
            for suggestion in suggestions:
                self._create_suggestion_button(suggestion, layout)
    
    def _create_suggestion_button(self, suggestion: Dict[str, Any], parent_layout):
        """Create a button for a cleaning suggestion."""
        action_text = suggestion.get('description', 'Unknown action')
        
        button = QPushButton(f"🔧 {action_text}")
        button.setObjectName("actionButton")
        button.clicked.connect(lambda: self.action_requested.emit(suggestion))
        
        parent_layout.addWidget(button)
    
    def _get_severity_icon(self, severity: str) -> str:
        """Get the appropriate icon for severity level."""
        icons = {
            'high': '🔴',
            'medium': '🟡', 
            'low': '🟢'
        }
        return icons.get(severity, '⚪')
    
    def apply_styling(self):
        """Apply styling to the issue card."""
        self.setObjectName("issueCard")
        
        severity = self.issue_data.get('severity', 'low')
        border_colors = {
            'high': '#f44336',
            'medium': '#ff9800',
            'low': '#4caf50'
        }
        border_color = border_colors.get(severity, '#404040')
        
        style = f"""
        QWidget#issueCard {{
            background-color: #2d2d2d;
            border: 2px solid {border_color};
            border-radius: 8px;
            margin: 8px 4px;
        }}
        
        QWidget#issueCard:hover {{
            background-color: #353535;
        }}
        
        QLabel#severityIcon {{
            font-size: 20px;
            margin-right: 8px;
        }}
        
        QLabel#columnLabel {{
            color: #ffffff;
            font-size: 16px;
            font-weight: bold;
        }}
        
        QLabel#severityHigh {{
            color: #f44336;
            font-size: 12px;
            font-weight: bold;
            padding: 4px 8px;
            background-color: #f4433620;
            border-radius: 4px;
        }}
        
        QLabel#severityMedium {{
            color: #ff9800;
            font-size: 12px;
            font-weight: bold;
            padding: 4px 8px;
            background-color: #ff980020;
            border-radius: 4px;
        }}
        
        QLabel#severityLow {{
            color: #4caf50;
            font-size: 12px;
            font-weight: bold;
            padding: 4px 8px;
            background-color: #4caf5020;
            border-radius: 4px;
        }}
        
        QLabel#issueDescription {{
            color: #b3b3b3;
            font-size: 14px;
            line-height: 1.4;
        }}
        
        QLabel#suggestionsTitle {{
            color: #ffffff;
            font-size: 13px;
            font-weight: bold;
            margin-top: 8px;
        }}
        
        QPushButton#actionButton {{
            background-color: #0078d7;
            color: white;
            border: none;
            padding: 8px 16px;
            border-radius: 4px;
            font-weight: 500;
            text-align: left;
            margin: 2px 0px;
        }}
        
        QPushButton#actionButton:hover {{
            background-color: #106ebe;
        }}
        
        QPushButton#actionButton:pressed {{
            background-color: #005a9e;
        }}
        """
        
        self.setStyleSheet(style)


class CleaningTab(QWidget):
    """
    Cleaning assistant tab component for displaying data quality issues and fixes.
    
    Provides:
    - Automatic detection of data quality issues
    - Categorized display of problems
    - One-click cleaning suggestions
    - Progress tracking for applied fixes
    """
    
    # Signal emitted when a cleaning action is requested
    cleaning_action_requested = pyqtSignal(dict)
    
    def __init__(self):
        """Initialize the cleaning tab."""
        super().__init__()
        self.cleaning_issues = {}
        self.setup_ui()
        self.apply_styling()
    
    def setup_ui(self):
        """Setup the cleaning tab user interface."""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(16)
        
        # Tab title
        title = QLabel("🧹 AI Data Cleaning Assistant")
        title.setObjectName("tabTitle")
        layout.addWidget(title)
        
        # Summary section
        self.setup_summary_section(layout)
        
        # Issues tabs
        self.setup_issues_section(layout)
    
    def setup_summary_section(self, parent_layout):
        """Setup the cleaning summary section."""
        # Summary frame
        summary_frame = QFrame()
        summary_frame.setObjectName("summaryFrame")
        summary_layout = QVBoxLayout(summary_frame)
        summary_layout.setContentsMargins(16, 16, 16, 16)
        
        # Summary title
        summary_title = QLabel("📊 Data Quality Summary")
        summary_title.setObjectName("summaryTitle")
        summary_layout.addWidget(summary_title)
        
        # Summary content
        self.summary_content = QLabel("Run analysis to see data quality assessment...")
        self.summary_content.setObjectName("summaryContent")
        self.summary_content.setWordWrap(True)
        summary_layout.addWidget(self.summary_content)
        
        # Bulk actions
        bulk_layout = QHBoxLayout()
        
        self.apply_all_button = QPushButton("🔧 Apply All Recommended Fixes")
        self.apply_all_button.setObjectName("bulkButton")
        self.apply_all_button.setEnabled(False)
        bulk_layout.addWidget(self.apply_all_button)
        
        self.apply_selected_button = QPushButton("✅ Apply Selected Fixes")
        self.apply_selected_button.setObjectName("bulkButton")
        self.apply_selected_button.setEnabled(False)
        bulk_layout.addWidget(self.apply_selected_button)
        
        bulk_layout.addStretch()
        summary_layout.addLayout(bulk_layout)
        
        parent_layout.addWidget(summary_frame)
    
    def setup_issues_section(self, parent_layout):
        """Setup the issues categorization section."""
        # Issues tabs
        self.issues_tabs = QTabWidget()
        parent_layout.addWidget(self.issues_tabs)
        
        # Create tabs for different issue categories
        self.setup_missing_data_tab()
        self.setup_outliers_tab()
        self.setup_duplicates_tab()
        self.setup_data_types_tab()
        self.setup_other_issues_tab()
    
    def setup_missing_data_tab(self):
        """Setup the missing data issues tab."""
        tab_widget = QWidget()
        layout = QVBoxLayout(tab_widget)
        layout.setContentsMargins(8, 8, 8, 8)
        
        # Scroll area for issues
        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        
        self.missing_widget = QWidget()
        self.missing_layout = QVBoxLayout(self.missing_widget)
        self.missing_layout.setAlignment(Qt.AlignmentFlag.AlignTop)
        
        # Placeholder
        self._create_placeholder(self.missing_layout, "No missing data issues found")
        
        scroll_area.setWidget(self.missing_widget)
        layout.addWidget(scroll_area)
        
        self.issues_tabs.addTab(tab_widget, "❓ Missing Data")
    
    def setup_outliers_tab(self):
        """Setup the outliers issues tab."""
        tab_widget = QWidget()
        layout = QVBoxLayout(tab_widget)
        layout.setContentsMargins(8, 8, 8, 8)
        
        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        
        self.outliers_widget = QWidget()
        self.outliers_layout = QVBoxLayout(self.outliers_widget)
        self.outliers_layout.setAlignment(Qt.AlignmentFlag.AlignTop)
        
        self._create_placeholder(self.outliers_layout, "No outlier issues detected")
        
        scroll_area.setWidget(self.outliers_widget)
        layout.addWidget(scroll_area)
        
        self.issues_tabs.addTab(tab_widget, "📊 Outliers")
    
    def setup_duplicates_tab(self):
        """Setup the duplicates issues tab."""
        tab_widget = QWidget()
        layout = QVBoxLayout(tab_widget)
        layout.setContentsMargins(8, 8, 8, 8)
        
        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        
        self.duplicates_widget = QWidget()
        self.duplicates_layout = QVBoxLayout(self.duplicates_widget)
        self.duplicates_layout.setAlignment(Qt.AlignmentFlag.AlignTop)
        
        self._create_placeholder(self.duplicates_layout, "No duplicate records found")
        
        scroll_area.setWidget(self.duplicates_widget)
        layout.addWidget(scroll_area)
        
        self.issues_tabs.addTab(tab_widget, "👯 Duplicates")
    
    def setup_data_types_tab(self):
        """Setup the data types issues tab."""
        tab_widget = QWidget()
        layout = QVBoxLayout(tab_widget)
        layout.setContentsMargins(8, 8, 8, 8)
        
        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        
        self.types_widget = QWidget()
        self.types_layout = QVBoxLayout(self.types_widget)
        self.types_layout.setAlignment(Qt.AlignmentFlag.AlignTop)
        
        self._create_placeholder(self.types_layout, "No data type issues detected")
        
        scroll_area.setWidget(self.types_widget)
        layout.addWidget(scroll_area)
        
        self.issues_tabs.addTab(tab_widget, "🔤 Data Types")
    
    def setup_other_issues_tab(self):
        """Setup the other issues tab."""
        tab_widget = QWidget()
        layout = QVBoxLayout(tab_widget)
        layout.setContentsMargins(8, 8, 8, 8)
        
        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        
        self.other_widget = QWidget()
        self.other_layout = QVBoxLayout(self.other_widget)
        self.other_layout.setAlignment(Qt.AlignmentFlag.AlignTop)
        
        self._create_placeholder(self.other_layout, "No other issues detected")
        
        scroll_area.setWidget(self.other_widget)
        layout.addWidget(scroll_area)
        
        self.issues_tabs.addTab(tab_widget, "⚠️ Other")
    
    def apply_styling(self):
        """Apply custom styling to the cleaning tab."""
        self.setObjectName("cleaningTab")
        
        style = """
        QWidget#cleaningTab {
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
        
        QFrame#summaryFrame {
            background-color: #2d2d2d;
            border: 1px solid #404040;
            border-radius: 8px;
        }
        
        QLabel#summaryTitle {
            color: #ffffff;
            font-size: 16px;
            font-weight: bold;
            margin-bottom: 8px;
        }
        
        QLabel#summaryContent {
            color: #b3b3b3;
            font-size: 14px;
            line-height: 1.4;
            margin-bottom: 16px;
        }
        
        QPushButton#bulkButton {
            background-color: #0078d7;
            color: white;
            border: none;
            padding: 10px 20px;
            border-radius: 6px;
            font-weight: 500;
            margin-right: 8px;
        }
        
        QPushButton#bulkButton:hover {
            background-color: #106ebe;
        }
        
        QPushButton#bulkButton:disabled {
            background-color: #404040;
            color: #666666;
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
            margin: 16px;
        }
        
        QTabWidget::pane {
            border: 1px solid #404040;
            background-color: #2d2d2d;
            border-radius: 4px;
        }
        
        QTabBar::tab {
            background: #383838;
            color: #b3b3b3;
            padding: 10px 16px;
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
    
    def _create_placeholder(self, layout, message: str):
        """Create a placeholder message."""
        placeholder = QLabel(message)
        placeholder.setObjectName("placeholderLabel")
        placeholder.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(placeholder)
    
    def update_cleaning_suggestions(self, cleaning_analysis: Dict[str, Any]):
        """Update the cleaning assistant with detected issues."""
        self.cleaning_issues = cleaning_analysis.get('issues', {})
        summary = cleaning_analysis.get('summary', {})
        
        # Update summary
        self.update_summary(summary)
        
        # Update issue tabs
        self.update_missing_data_issues()
        self.update_outliers_issues()
        self.update_duplicates_issues()
        self.update_data_types_issues()
        self.update_other_issues()
        
        # Enable bulk actions if there are issues
        total_issues = summary.get('total_issues', 0)
        self.apply_all_button.setEnabled(total_issues > 0)
        self.apply_selected_button.setEnabled(total_issues > 0)
    
    def update_summary(self, summary: Dict[str, Any]):
        """Update the summary section."""
        total_issues = summary.get('total_issues', 0)
        high_priority = summary.get('high_priority', 0)
        medium_priority = summary.get('medium_priority', 0)
        low_priority = summary.get('low_priority', 0)
        
        if total_issues == 0:
            summary_text = "🎉 Great! No data quality issues detected. Your dataset looks clean and ready for analysis."
        else:
            summary_text = (
                f"Found {total_issues} data quality issues:\n"
                f"• {high_priority} high priority issues 🔴\n"
                f"• {medium_priority} medium priority issues 🟡\n" 
                f"• {low_priority} low priority issues 🟢\n\n"
                f"Review the issues below and apply suggested fixes to improve data quality."
            )
        
        self.summary_content.setText(summary_text)
    
    def update_missing_data_issues(self):
        """Update the missing data tab."""
        self._clear_layout(self.missing_layout)
        
        missing_issues = self.cleaning_issues.get('missing_data', [])
        if not missing_issues:
            self._create_placeholder(self.missing_layout, "🎉 No missing data issues found")
            return
        
        for issue in missing_issues:
            card = CleaningIssueCard(issue)
            card.action_requested.connect(self.cleaning_action_requested.emit)
            self.missing_layout.addWidget(card)
    
    def update_outliers_issues(self):
        """Update the outliers tab."""
        self._clear_layout(self.outliers_layout)
        
        outlier_issues = self.cleaning_issues.get('outliers', [])
        if not outlier_issues:
            self._create_placeholder(self.outliers_layout, "🎉 No outlier issues detected")
            return
        
        for issue in outlier_issues:
            card = CleaningIssueCard(issue)
            card.action_requested.connect(self.cleaning_action_requested.emit)
            self.outliers_layout.addWidget(card)
    
    def update_duplicates_issues(self):
        """Update the duplicates tab."""
        self._clear_layout(self.duplicates_layout)
        
        duplicate_issues = self.cleaning_issues.get('duplicates', [])
        if not duplicate_issues:
            self._create_placeholder(self.duplicates_layout, "🎉 No duplicate records found")
            return
        
        for issue in duplicate_issues:
            card = CleaningIssueCard(issue)
            card.action_requested.connect(self.cleaning_action_requested.emit)
            self.duplicates_layout.addWidget(card)
    
    def update_data_types_issues(self):
        """Update the data types tab."""
        self._clear_layout(self.types_layout)
        
        # Combine data type related issues
        type_issues = []
        type_issues.extend(self.cleaning_issues.get('data_types', []))
        type_issues.extend(self.cleaning_issues.get('cardinality', []))
        type_issues.extend(self.cleaning_issues.get('variance', []))
        
        if not type_issues:
            self._create_placeholder(self.types_layout, "🎉 No data type issues detected")
            return
        
        for issue in type_issues:
            card = CleaningIssueCard(issue)
            card.action_requested.connect(self.cleaning_action_requested.emit)
            self.types_layout.addWidget(card)
    
    def update_other_issues(self):
        """Update the other issues tab."""
        self._clear_layout(self.other_layout)
        
        other_issues = self.cleaning_issues.get('text_quality', [])
        if not other_issues:
            self._create_placeholder(self.other_layout, "🎉 No other issues detected")
            return
        
        for issue in other_issues:
            card = CleaningIssueCard(issue)
            card.action_requested.connect(self.cleaning_action_requested.emit)
            self.other_layout.addWidget(card)
    
    def _clear_layout(self, layout):
        """Clear all widgets from a layout."""
        while layout.count():
            child = layout.takeAt(0)
            if child.widget():
                child.widget().setParent(None)
