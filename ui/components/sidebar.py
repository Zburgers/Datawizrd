"""
DataWizrd v2.0 - Sidebar Component

This module contains the sidebar component for the main window.
Provides controls for file operations, feature selection, and data export.

Features:
- File loading controls
- Target variable selection
- Feature importance display with checkboxes
- Row count selection
- Export controls
- Modern styling with dark theme
"""

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QLabel, 
    QComboBox, QScrollArea, QCheckBox, QSlider, QFrame,
    QSpacerItem, QSizePolicy, QGroupBox
)
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QFont
from typing import Dict, List, Optional


class Sidebar(QWidget):
    """
    Sidebar component containing all main controls for the application.
    
    Provides an organized interface for:
    - File operations
    - Analysis controls
    - Feature selection with importance scores
    - Data export options
    """
    
    # Signals
    load_file_requested = pyqtSignal()
    analysis_requested = pyqtSignal(str)  # target column
    export_requested = pyqtSignal()
    feature_selection_changed = pyqtSignal(list)  # selected features
    
    def __init__(self):
        """Initialize the sidebar with all controls."""
        super().__init__()
        self.feature_checkboxes: Dict[str, QCheckBox] = {}
        self.feature_scores: Dict[str, float] = {}
        
        # Set up scrollable content
        self.setup_scrollable_ui()
        self.apply_styling()
    
    def setup_scrollable_ui(self):
        """Set up the scrollable sidebar UI."""
        # Main layout for the sidebar
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(10, 10, 10, 10)
        main_layout.setSpacing(10)
        
        # Create scroll area
        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        scroll_area.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        
        # Create scrollable content widget
        content_widget = QWidget()
        content_layout = QVBoxLayout(content_widget)
        content_layout.setContentsMargins(5, 5, 5, 5)
        content_layout.setSpacing(8)
        
        # File Loading Section
        file_group = QGroupBox("File Operations")
        file_layout = QVBoxLayout(file_group)
        file_layout.setSpacing(5)
        
        self.load_button = QPushButton("Load CSV File")
        self.load_button.clicked.connect(self.load_file_requested.emit)
        file_layout.addWidget(self.load_button)
        
        self.file_info_label = QLabel("No file loaded")
        self.file_info_label.setWordWrap(True)
        file_layout.addWidget(self.file_info_label)
        
        content_layout.addWidget(file_group)
        
        # Target Variable Section
        target_group = QGroupBox("Target Variable")
        target_layout = QVBoxLayout(target_group)
        target_layout.setSpacing(5)
        
        target_layout.addWidget(QLabel("Select target column:"))
        self.target_combo = QComboBox()
        self.target_combo.currentTextChanged.connect(self.on_target_changed)
        target_layout.addWidget(self.target_combo)
        
        content_layout.addWidget(target_group)
        
        # Analysis Section
        analysis_group = QGroupBox("Analysis")
        analysis_layout = QVBoxLayout(analysis_group)
        analysis_layout.setSpacing(5)
        
        self.analyze_button = QPushButton("🔍 Run Analysis")
        self.analyze_button.setObjectName("primaryButton")
        self.analyze_button.setEnabled(False)
        self.analyze_button.clicked.connect(self._on_analysis_clicked)
        analysis_layout.addWidget(self.analyze_button)
        
        content_layout.addWidget(analysis_group)
        
        # Feature Selection Section
        features_group = QGroupBox("Feature Selection")
        features_layout = QVBoxLayout(features_group)
        features_layout.setSpacing(5)
        
        # Select All/None buttons
        button_layout = QHBoxLayout()
        self.select_all_btn = QPushButton("Select All")
        self.select_none_btn = QPushButton("Select None")
        self.select_all_btn.clicked.connect(self.select_all_features)
        self.select_none_btn.clicked.connect(self.select_no_features)
        button_layout.addWidget(self.select_all_btn)
        button_layout.addWidget(self.select_none_btn)
        features_layout.addLayout(button_layout)
        
        # Features list container
        self.features_container = QWidget()
        self.features_layout = QVBoxLayout(self.features_container)
        self.features_layout.setContentsMargins(0, 0, 0, 0)
        self.features_layout.setSpacing(3)
        features_layout.addWidget(self.features_container)
        
        # Feature info label
        self.feature_info_label = QLabel("No features loaded")
        self.feature_info_label.setObjectName("infoLabel")
        features_layout.addWidget(self.feature_info_label)
        
        content_layout.addWidget(features_group)
        
        # Export Section
        export_group = QGroupBox("Export")
        export_layout = QVBoxLayout(export_group)
        export_layout.setSpacing(5)
        
        # Row count selection
        row_layout = QHBoxLayout()
        row_layout.addWidget(QLabel("Rows:"))
        self.row_label = QLabel("1,000")
        row_layout.addWidget(self.row_label)
        export_layout.addLayout(row_layout)
        
        self.row_slider = QSlider(Qt.Orientation.Horizontal)
        self.row_slider.setRange(100, 10000)
        self.row_slider.setValue(1000)
        self.row_slider.valueChanged.connect(self._on_row_count_changed)
        export_layout.addWidget(self.row_slider)
        
        self.export_button = QPushButton("Export Selected Features")
        self.export_button.clicked.connect(self.export_features)
        self.export_button.setEnabled(False)
        export_layout.addWidget(self.export_button)
        
        content_layout.addWidget(export_group)
        
        # Add stretch to push everything to top
        content_layout.addStretch()
        
        # Set up scroll area
        scroll_area.setWidget(content_widget)
        main_layout.addWidget(scroll_area)
    
    def setup_file_section(self, parent_layout):
        """Setup the file loading section."""
        # Section title
        title = self.create_section_title("📁 Data Loading")
        parent_layout.addWidget(title)
        
        # Load button
        self.load_button = QPushButton("Load CSV File")
        self.load_button.setObjectName("primaryButton")
        self.load_button.clicked.connect(self.load_file_requested.emit)
        parent_layout.addWidget(self.load_button)
        
        # File info label
        self.file_label = QLabel("No file loaded")
        self.file_label.setObjectName("fileInfo")
        self.file_label.setWordWrap(True)
        parent_layout.addWidget(self.file_label)
        
        # Add separator
        parent_layout.addWidget(self.create_separator())
    
    def setup_analysis_section(self, parent_layout):
        """Setup the analysis controls section."""
        # Section title
        title = self.create_section_title("🎯 Target Analysis")
        parent_layout.addWidget(title)
        
        # Target selection
        target_label = QLabel("Select Target Column:")
        target_label.setObjectName("sectionLabel")
        parent_layout.addWidget(target_label)
        
        self.target_combo = QComboBox()
        self.target_combo.setEnabled(False)
        parent_layout.addWidget(self.target_combo)
        
        # Analysis button
        self.analyze_button = QPushButton("🔍 Run Analysis")
        self.analyze_button.setObjectName("primaryButton")
        self.analyze_button.setEnabled(False)
        self.analyze_button.clicked.connect(self._on_analysis_clicked)
        parent_layout.addWidget(self.analyze_button)
        
        # Add separator
        parent_layout.addWidget(self.create_separator())
    
    def setup_feature_section(self, parent_layout):
        """Setup the feature selection section."""
        # Section title
        title = self.create_section_title("✅ Feature Selection")
        parent_layout.addWidget(title)
        
        # Info label
        self.feature_info_label = QLabel("Load data to see features")
        self.feature_info_label.setObjectName("infoLabel")
        parent_layout.addWidget(self.feature_info_label)
        
        # Selection controls at the top
        controls_layout = QHBoxLayout()
        
        self.select_all_button = QPushButton("All")
        self.select_all_button.setObjectName("secondaryButton")
        self.select_all_button.setEnabled(False)
        self.select_all_button.clicked.connect(self._select_all_features)
        
        self.select_none_button = QPushButton("None")
        self.select_none_button.setObjectName("secondaryButton")
        self.select_none_button.setEnabled(False)
        self.select_none_button.clicked.connect(self._select_no_features)
        
        controls_layout.addWidget(self.select_all_button)
        controls_layout.addWidget(self.select_none_button)
        controls_layout.addStretch()  # Push buttons to left
        parent_layout.addLayout(controls_layout)
        
        # Scroll area for feature checkboxes - make it flexible
        self.feature_scroll = QScrollArea()
        self.feature_scroll.setWidgetResizable(True)
        self.feature_scroll.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        self.feature_scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.feature_scroll.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        
        # Widget to contain checkboxes
        self.feature_widget = QWidget()
        self.feature_layout = QVBoxLayout(self.feature_widget)
        self.feature_layout.setAlignment(Qt.AlignmentFlag.AlignTop)
        self.feature_layout.setSpacing(2)
        self.feature_layout.setContentsMargins(4, 4, 4, 4)
        
        self.feature_scroll.setWidget(self.feature_widget)
        parent_layout.addWidget(self.feature_scroll)
        
        # Add separator
        parent_layout.addWidget(self.create_separator())
    
    def setup_export_section(self, parent_layout):
        """Setup the export controls section."""
        # Section title
        title = self.create_section_title("💾 Export Data")
        parent_layout.addWidget(title)
        
        # Row count selection
        row_label = QLabel("Number of Rows:")
        row_label.setObjectName("sectionLabel")
        parent_layout.addWidget(row_label)
        
        # Row slider container
        row_container = QHBoxLayout()
        
        self.row_slider = QSlider(Qt.Orientation.Horizontal)
        self.row_slider.setEnabled(False)
        self.row_slider.valueChanged.connect(self._on_row_count_changed)
        
        self.row_label = QLabel("0")
        self.row_label.setObjectName("valueLabel")
        self.row_label.setFixedWidth(60)
        
        row_container.addWidget(self.row_slider)
        row_container.addWidget(self.row_label)
        parent_layout.addLayout(row_container)
        
        # Export button
        self.export_button = QPushButton("📤 Export CSV")
        self.export_button.setObjectName("primaryButton")
        self.export_button.setEnabled(False)
        self.export_button.clicked.connect(self.export_requested.emit)
        parent_layout.addWidget(self.export_button)
    
    def create_section_title(self, text: str) -> QLabel:
        """Create a styled section title label."""
        label = QLabel(text)
        label.setObjectName("sectionTitle")
        font = label.font()
        font.setPointSize(12)  # Reduced from 14 for better fit
        font.setBold(True)
        label.setFont(font)
        return label
    
    def create_separator(self) -> QFrame:
        """Create a horizontal separator line."""
        separator = QFrame()
        separator.setFrameShape(QFrame.Shape.HLine)
        separator.setFrameShadow(QFrame.Shadow.Sunken)
        separator.setObjectName("separator")
        return separator
    
    def apply_styling(self):
        """Apply custom styling to the sidebar."""
        self.setObjectName("sidebar")
        
        # Sidebar-specific styles
        sidebar_style = """
        QWidget#sidebar {
            background-color: #2d2d2d;
            border-right: 1px solid #404040;
        }
        
        QLabel#sectionTitle {
            color: #ffffff;
            font-weight: bold;
            font-size: 11px;
            margin: 4px 0px 2px 0px;
            padding: 2px 0px;
        }
        
        QLabel#sectionLabel {
            color: #b3b3b3;
            font-weight: 500;
            margin: 2px 0px 1px 0px;
            font-size: 11px;
        }
        
        QLabel#infoLabel {
            color: #888888;
            font-style: italic;
            font-size: 10px;
            margin: 2px 0px;
        }
        
        QLabel#fileInfo {
            color: #40a9ff;
            font-size: 12px;
            margin: 4px 0px;
            padding: 8px;
            background-color: #1a1a1a;
            border-radius: 4px;
            border: 1px solid #0078d7;
        }
        
        QLabel#valueLabel {
            color: #ffffff;
            font-weight: bold;
            text-align: center;
        }
        
        QPushButton#primaryButton {
            background-color: #0078d7;
            color: white;
            border: none;
            padding: 8px;
            border-radius: 4px;
            font-weight: 500;
            font-size: 11px;
            min-height: 12px;
            margin: 2px 0px;
        }
        
        QPushButton#primaryButton:hover {
            background-color: #106ebe;
        }
        
        QPushButton#primaryButton:disabled {
            background-color: #404040;
            color: #666666;
        }
        
        QPushButton#secondaryButton {
            background-color: #383838;
            color: white;
            border: 1px solid #555555;
            padding: 4px 8px;
            border-radius: 3px;
            font-size: 10px;
            margin: 1px;
        }
        
        QPushButton#secondaryButton:hover {
            background-color: #4a4a4a;
            border-color: #0078d7;
        }
        
        QPushButton#secondaryButton:disabled {
            background-color: #2a2a2a;
            color: #555555;
            border-color: #333333;
        }
        
        QFrame#separator {
            color: #404040;
            margin: 8px 0px;
        }
        
        QCheckBox {
            color: #ffffff;
            spacing: 6px;
            padding: 1px;
            font-size: 10px;
            margin: 1px 0px;
        }
        
        QCheckBox::indicator {
            width: 14px;
            height: 14px;
            border: 2px solid #555555;
            border-radius: 2px;
            background-color: #2d2d2d;
        }
        
        QCheckBox::indicator:checked {
            background-color: #0078d7;
            border-color: #0078d7;
        }
        
        QCheckBox::indicator:hover {
            border-color: #40a9ff;
        }
        
        QScrollArea {
            border: 1px solid #404040;
            border-radius: 4px;
            background-color: #1e1e1e;
        }
        """
        
        self.setStyleSheet(sidebar_style)
    
    def update_data_info(self, file_info: Dict):
        """Update the file information display."""
        info_text = (
            f"📄 {file_info['name']}\n"
            f"📊 {file_info['rows']:,} rows × {file_info['columns']} columns\n"
            f"💽 {file_info['size_mb']:.1f} MB"
        )
        self.file_info_label.setText(info_text)
    
    def populate_target_columns(self, columns: List[str]):
        """Populate the target column dropdown."""
        self.target_combo.clear()
        self.target_combo.addItems(columns)
        self.target_combo.setEnabled(True)
    
    def populate_feature_list(self, columns: List[str]):
        """Populate the feature selection list."""
        # Clear existing checkboxes
        self._clear_feature_list()
        
        # Create checkboxes for each column
        for column in columns:
            # Truncate long column names to prevent overflow
            display_name = column if len(column) <= 25 else column[:22] + "..."
            
            checkbox = QCheckBox(display_name)
            checkbox.setToolTip(column)  # Show full name in tooltip
            checkbox.setChecked(True)  # Default all selected
            checkbox.stateChanged.connect(self._on_feature_selection_changed)
            
            # Store the actual column name as data
            checkbox.setProperty("column_name", column)
            
            self.feature_checkboxes[column] = checkbox
            self.features_layout.addWidget(checkbox)
        
        # Update info label
        self.feature_info_label.setText(f"{len(columns)} features available")
        
        # Enable controls
        self.select_all_btn.setEnabled(True)
        self.select_none_btn.setEnabled(True)
    
    def update_feature_importance(self, scores: Dict[str, float]):
        """Update feature checkboxes with importance scores."""
        self.feature_scores = scores
        
        # Sort features by importance (highest first)
        sorted_features = sorted(scores.items(), key=lambda x: x[1], reverse=True)
        
        # Update checkbox text with importance scores
        for feature, score in sorted_features:
            if feature in self.feature_checkboxes:
                checkbox = self.feature_checkboxes[feature]
                # Format: Short name (0.123)
                display_name = feature if len(feature) <= 20 else feature[:17] + "..."
                display_text = f"{display_name} ({score:.3f})"
                checkbox.setText(display_text)
                checkbox.setToolTip(f"{feature}: {score:.6f}")
        
        # Update info label
        self.feature_info_label.setText(f"{len(scores)} features analyzed")
    
    def get_selected_target(self) -> str:
        """Get the currently selected target column."""
        return self.target_combo.currentText()
    
    def get_selected_features(self) -> List[str]:
        """Get list of selected feature names."""
        selected = []
        for feature, checkbox in self.feature_checkboxes.items():
            if checkbox.isChecked():
                # Use the actual column name stored as property
                column_name = checkbox.property("column_name")
                if column_name:
                    selected.append(column_name)
                else:
                    selected.append(feature)  # Fallback to key
        return selected
    
    def get_selected_row_count(self) -> int:
        """Get the selected number of rows for export."""
        return self.row_slider.value()
    
    def set_analysis_enabled(self, enabled: bool):
        """Enable or disable analysis controls."""
        self.analyze_button.setEnabled(enabled)
        self.target_combo.setEnabled(enabled)
    
    def set_export_enabled(self, enabled: bool):
        """Enable or disable export controls."""
        self.export_button.setEnabled(enabled)
        self.row_slider.setEnabled(enabled)
    
    def setup_row_slider(self, max_rows: int):
        """Setup the row count slider with maximum value."""
        self.row_slider.setRange(1, max_rows)
        self.row_slider.setValue(max_rows)
        self._on_row_count_changed(max_rows)
        self.row_slider.setEnabled(True)
    
    def _clear_feature_list(self):
        """Clear all feature checkboxes."""
        for checkbox in self.feature_checkboxes.values():
            checkbox.setParent(None)
        self.feature_checkboxes.clear()
    
    def _select_all_features(self):
        """Select all feature checkboxes."""
        for checkbox in self.feature_checkboxes.values():
            checkbox.setChecked(True)
    
    def _select_no_features(self):
        """Deselect all feature checkboxes."""
        for checkbox in self.feature_checkboxes.values():
            checkbox.setChecked(False)
    
    def _on_analysis_clicked(self):
        """Handle analysis button click."""
        target = self.get_selected_target()
        self.analysis_requested.emit(target)
    
    def _on_feature_selection_changed(self):
        """Handle changes in feature selection."""
        selected_features = self.get_selected_features()
        self.feature_selection_changed.emit(selected_features)
    
    def _on_row_count_changed(self, value: int):
        """Handle row count slider changes."""
        self.row_label.setText(f"{value:,}")
    
    def on_target_changed(self, target: str):
        """Handle target variable selection change."""
        self.analysis_requested.emit(target)
    
    def select_all_features(self):
        """Select all feature checkboxes."""
        for checkbox in self.feature_checkboxes.values():
            checkbox.setChecked(True)
        self._on_feature_selection_changed()
    
    def select_no_features(self):
        """Deselect all feature checkboxes."""
        for checkbox in self.feature_checkboxes.values():
            checkbox.setChecked(False)
        self._on_feature_selection_changed()
    
    def export_features(self):
        """Handle export button click."""
        self.export_requested.emit()
