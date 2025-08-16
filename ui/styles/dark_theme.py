"""
DataWizrd v2.0 - Modern Dark Theme Styling

This module contains the modern dark theme styling for the DataWizrd application.
Provides a sleek, professional look with good contrast and visual hierarchy.

Features:
- Dark background with accent colors
- Consistent widget styling
- Modern button and input designs
- Tab styling with clear selection states
- Optimized for long data analysis sessions
"""

from PyQt6.QtWidgets import QApplication
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QPalette, QColor


def apply_dark_theme(app: QApplication):
    """
    Apply a modern dark theme to the entire application.
    
    Args:
        app: QApplication instance to style
    """
    # Define color palette
    colors = {
        'primary': '#1e1e1e',      # Main background
        'secondary': '#2d2d2d',     # Secondary background
        'surface': '#383838',       # Widget surfaces
        'accent': '#0078d7',        # Primary accent (blue)
        'accent_hover': '#106ebe',  # Accent hover state
        'accent_light': '#40a9ff',  # Light accent
        'text_primary': '#ffffff',  # Primary text
        'text_secondary': '#b3b3b3', # Secondary text
        'text_disabled': '#666666', # Disabled text
        'border': '#404040',        # Border color
        'error': '#f44336',         # Error color
        'success': '#4caf50',       # Success color
        'warning': '#ff9800',       # Warning color
    }
    
    # Create custom palette
    palette = QPalette()
    
    # Window colors
    palette.setColor(QPalette.ColorRole.Window, QColor(colors['primary']))
    palette.setColor(QPalette.ColorRole.WindowText, QColor(colors['text_primary']))
    
    # Base colors (for input fields, tables, etc.)
    palette.setColor(QPalette.ColorRole.Base, QColor(colors['secondary']))
    palette.setColor(QPalette.ColorRole.AlternateBase, QColor(colors['surface']))
    
    # Text colors
    palette.setColor(QPalette.ColorRole.Text, QColor(colors['text_primary']))
    palette.setColor(QPalette.ColorRole.BrightText, QColor(colors['text_primary']))
    
    # Button colors
    palette.setColor(QPalette.ColorRole.Button, QColor(colors['surface']))
    palette.setColor(QPalette.ColorRole.ButtonText, QColor(colors['text_primary']))
    
    # Highlight colors
    palette.setColor(QPalette.ColorRole.Highlight, QColor(colors['accent']))
    palette.setColor(QPalette.ColorRole.HighlightedText, QColor(colors['text_primary']))
    
    # Disabled colors
    palette.setColor(QPalette.ColorGroup.Disabled, QPalette.ColorRole.WindowText, QColor(colors['text_disabled']))
    palette.setColor(QPalette.ColorGroup.Disabled, QPalette.ColorRole.Text, QColor(colors['text_disabled']))
    palette.setColor(QPalette.ColorGroup.Disabled, QPalette.ColorRole.ButtonText, QColor(colors['text_disabled']))
    
    # Apply palette
    app.setPalette(palette)
    
    # Apply comprehensive stylesheet
    stylesheet = f"""
    /* === GLOBAL STYLES === */
    QWidget {{
        background-color: {colors['primary']};
        color: {colors['text_primary']};
        font-family: 'Segoe UI', 'Roboto', 'Helvetica Neue', Arial, sans-serif;
        font-size: 13px;
        selection-background-color: {colors['accent']};
    }}
    
    /* === MAIN WINDOW === */
    QMainWindow {{
        background-color: {colors['primary']};
        border: none;
    }}
    
    /* === BUTTONS === */
    QPushButton {{
        background-color: {colors['accent']};
        color: {colors['text_primary']};
        border: none;
        padding: 10px 20px;
        border-radius: 6px;
        font-weight: 500;
        font-size: 13px;
        min-height: 20px;
    }}
    
    QPushButton:hover {{
        background-color: {colors['accent_hover']};
    }}
    
    QPushButton:pressed {{
        background-color: {colors['accent_hover']};
    }}
    
    QPushButton:disabled {{
        background-color: {colors['surface']};
        color: {colors['text_disabled']};
    }}
    
    /* Secondary button style */
    QPushButton[styleClass="secondary"] {{
        background-color: {colors['surface']};
        border: 1px solid {colors['border']};
    }}
    
    QPushButton[styleClass="secondary"]:hover {{
        background-color: {colors['secondary']};
        border-color: {colors['accent']};
    }}
    
    /* === INPUTS === */
    QLineEdit, QTextEdit, QPlainTextEdit {{
        background-color: {colors['secondary']};
        border: 1px solid {colors['border']};
        border-radius: 4px;
        padding: 8px;
        font-size: 13px;
        selection-background-color: {colors['accent']};
    }}
    
    QLineEdit:focus, QTextEdit:focus, QPlainTextEdit:focus {{
        border-color: {colors['accent']};
        outline: none;
    }}
    
    /* === COMBOBOX === */
    QComboBox {{
        background-color: {colors['secondary']};
        border: 1px solid {colors['border']};
        border-radius: 4px;
        padding: 8px 12px;
        min-width: 120px;
    }}
    
    QComboBox:hover {{
        border-color: {colors['accent']};
    }}
    
    QComboBox::drop-down {{
        border: none;
        width: 20px;
    }}
    
    QComboBox::down-arrow {{
        image: none;
        border-left: 4px solid transparent;
        border-right: 4px solid transparent;
        border-top: 4px solid {colors['text_secondary']};
        margin-right: 8px;
    }}
    
    QComboBox QAbstractItemView {{
        background-color: {colors['secondary']};
        border: 1px solid {colors['border']};
        selection-background-color: {colors['accent']};
        outline: none;
    }}
    
    /* === TABS === */
    QTabWidget::pane {{
        border: 1px solid {colors['border']};
        background-color: {colors['secondary']};
        border-radius: 4px;
    }}
    
    QTabBar::tab {{
        background-color: {colors['surface']};
        color: {colors['text_secondary']};
        padding: 8px 16px;
        margin-right: 1px;
        border-top-left-radius: 4px;
        border-top-right-radius: 4px;
        font-weight: 500;
        font-size: 12px;
        min-width: 60px;
        max-width: 120px;
    }}
    
    QTabBar::tab:selected {{
        background-color: {colors['accent']};
        color: {colors['text_primary']};
    }}
    
    QTabBar::tab:hover:!selected {{
        background-color: {colors['secondary']};
        color: {colors['text_primary']};
    }}
    
    QTabBar::scroller {{
        width: 20px;
    }}
    
    QTabBar QToolButton {{
        background-color: {colors['surface']};
        border: 1px solid {colors['border']};
        border-radius: 2px;
        margin: 2px;
    }}
    
    QTabBar QToolButton:hover {{
        background-color: {colors['accent']};
    }}
    
    /* === TABLES === */
    QTableWidget {{
        background-color: {colors['secondary']};
        alternate-background-color: {colors['surface']};
        border: 1px solid {colors['border']};
        border-radius: 4px;
        gridline-color: {colors['border']};
        selection-background-color: {colors['accent']};
    }}
    
    QTableWidget::item {{
        padding: 8px;
        border: none;
    }}
    
    QTableWidget::item:selected {{
        background-color: {colors['accent']};
        color: {colors['text_primary']};
    }}
    
    QHeaderView::section {{
        background-color: {colors['surface']};
        color: {colors['text_primary']};
        padding: 10px;
        border: none;
        border-right: 1px solid {colors['border']};
        border-bottom: 1px solid {colors['border']};
        font-weight: 600;
    }}
    
    /* === SCROLLBARS === */
    QScrollBar:vertical {{
        background-color: {colors['secondary']};
        width: 12px;
        border-radius: 6px;
    }}
    
    QScrollBar::handle:vertical {{
        background-color: {colors['surface']};
        border-radius: 6px;
        min-height: 20px;
    }}
    
    QScrollBar::handle:vertical:hover {{
        background-color: {colors['accent']};
    }}
    
    QScrollBar:horizontal {{
        background-color: {colors['secondary']};
        height: 12px;
        border-radius: 6px;
    }}
    
    QScrollBar::handle:horizontal {{
        background-color: {colors['surface']};
        border-radius: 6px;
        min-width: 20px;
    }}
    
    QScrollBar::handle:horizontal:hover {{
        background-color: {colors['accent']};
    }}
    
    QScrollBar::add-line, QScrollBar::sub-line {{
        border: none;
        background: none;
    }}
    
    /* === CHECKBOXES === */
    QCheckBox {{
        spacing: 8px;
        color: {colors['text_primary']};
    }}
    
    QCheckBox::indicator {{
        width: 18px;
        height: 18px;
        border: 2px solid {colors['border']};
        border-radius: 3px;
        background-color: {colors['secondary']};
    }}
    
    QCheckBox::indicator:checked {{
        background-color: {colors['accent']};
        border-color: {colors['accent']};
        image: none;
    }}
    
    QCheckBox::indicator:hover {{
        border-color: {colors['accent']};
    }}
    
    /* === SLIDERS === */
    QSlider::groove:horizontal {{
        border: none;
        height: 6px;
        background-color: {colors['surface']};
        border-radius: 3px;
    }}
    
    QSlider::handle:horizontal {{
        background-color: {colors['accent']};
        width: 18px;
        height: 18px;
        border-radius: 9px;
        margin: -6px 0;
    }}
    
    QSlider::handle:horizontal:hover {{
        background-color: {colors['accent_light']};
    }}
    
    /* === LABELS === */
    QLabel {{
        color: {colors['text_primary']};
        background: transparent;
    }}
    
    QLabel[styleClass="title"] {{
        font-size: 18px;
        font-weight: 600;
        color: {colors['text_primary']};
        margin: 10px 0;
    }}
    
    QLabel[styleClass="subtitle"] {{
        font-size: 14px;
        font-weight: 500;
        color: {colors['text_secondary']};
        margin: 5px 0;
    }}
    
    QLabel[styleClass="caption"] {{
        font-size: 11px;
        color: {colors['text_secondary']};
    }}
    
    /* === SCROLL AREAS === */
    QScrollArea {{
        background-color: {colors['secondary']};
        border: 1px solid {colors['border']};
        border-radius: 4px;
    }}
    
    QScrollArea > QWidget > QWidget {{
        background-color: {colors['secondary']};
    }}
    
    /* === MESSAGE BOXES === */
    QMessageBox {{
        background-color: {colors['secondary']};
        color: {colors['text_primary']};
    }}
    
    QMessageBox QLabel {{
        color: {colors['text_primary']};
    }}
    
    /* === PROGRESS BARS === */
    QProgressBar {{
        background-color: {colors['surface']};
        border: 1px solid {colors['border']};
        border-radius: 4px;
        text-align: center;
        color: {colors['text_primary']};
    }}
    
    QProgressBar::chunk {{
        background-color: {colors['accent']};
        border-radius: 3px;
    }}
    
    /* === TOOLTIPS === */
    QToolTip {{
        background-color: {colors['surface']};
        color: {colors['text_primary']};
        border: 1px solid {colors['border']};
        padding: 8px;
        border-radius: 4px;
        font-size: 12px;
    }}
    """
    
    app.setStyleSheet(stylesheet)
