#!/usr/bin/env python3
"""
DataWizrd v2.0 - Intelligent Data Preprocessing & EDA Assistant

Main entry point for the DataWizrd application.
This file initializes the PyQt6 application and launches the main window.

Author: DataWizrd Development Team
Version: 2.0
Date: August 16, 2025
"""

import sys
import os

# Add the current directory to Python path for module imports
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from PyQt6.QtWidgets import QApplication
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QIcon

from ui.main_window import DataWizrdMainWindow
from ui.styles.dark_theme import apply_dark_theme


def main():
    """
    Initialize and run the DataWizrd application.
    
    Sets up the PyQt6 application with modern styling and launches
    the main window with all integrated features.
    """
    # Create the QApplication instance
    app = QApplication(sys.argv)
    
    # Set application properties
    app.setApplicationName("DataWizrd")
    app.setApplicationVersion("2.0")
    app.setOrganizationName("DataWizrd Team")
    
    # Enable high DPI scaling for modern displays (PyQt6 handles this automatically)
    # These attributes are not needed in PyQt6 as DPI scaling is enabled by default
    
    # Apply modern dark theme
    apply_dark_theme(app)
    
    # Create and show the main window
    main_window = DataWizrdMainWindow()
    main_window.show()
    
    # Start the application event loop
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
