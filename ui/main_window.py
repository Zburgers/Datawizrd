"""
DataWizrd v2.0 - Main Application Window

This module contains the main application window with the complete user interface.
Integrates all components into a cohesive, modern data analysis environment.

Features:
- Modern tabbed interface with dedicated sections
- Efficient sidebar for controls and feature selection
- Integrated dashboard for visualizations
- Real-time analysis and cleaning suggestions
- Responsive design with dark theme
"""

import sys
from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QHBoxLayout, QVBoxLayout, QPushButton, 
    QLabel, QFileDialog, QTabWidget, QMessageBox, QProgressBar,
    QStatusBar, QSplitter, QApplication, QSizePolicy
)
from PyQt6.QtCore import Qt, pyqtSlot
from PyQt6.QtGui import QFont, QAction, QScreen

from core.data_manager import DataManager
from workers.analysis_worker import AnalysisWorker, PlotWorker, DataWorker
from ui.components.sidebar import Sidebar
from ui.components.dataset_tab import DatasetTab
from ui.components.dashboard_tab import DashboardTab
from ui.components.info_tab import InfoTab
from ui.components.cleaning_tab import CleaningTab
from ui.components.query_tab import QueryTab


class DataWizrdMainWindow(QMainWindow):
    """
    Main application window for DataWizrd v2.0.
    
    Provides the complete user interface with integrated components for
    data loading, analysis, visualization, and export functionality.
    """
    
    def __init__(self):
        """Initialize the main window and all components."""
        super().__init__()
        
        # Initialize core components
        self.data_manager = DataManager()
        self.current_analysis_results = {}
        
        # Initialize worker threads
        self.analysis_worker = None
        self.plot_worker = None
        self.data_worker = None
        
        # Setup the UI
        self.setup_ui()
        self.setup_menu_bar()
        self.setup_status_bar()
        
        # Connect signals
        self.connect_signals()
        
        # Initialize state
        self.set_initial_state()
    
    def setup_window_size(self):
        """Setup responsive window size based on screen dimensions."""
        # Get screen geometry
        screen = QApplication.primaryScreen()
        screen_geometry = screen.availableGeometry()
        
        # Calculate window size (80% of screen size, with reasonable limits)
        screen_width = screen_geometry.width()
        screen_height = screen_geometry.height()
        
        # Set window dimensions
        window_width = min(1400, int(screen_width * 0.85))  # Max 1400px or 85% of screen
        window_height = min(900, int(screen_height * 0.85))  # Max 900px or 85% of screen
        
        # Ensure minimum size
        window_width = max(1000, window_width)
        window_height = max(700, window_height)
        
        # Center window on screen
        x = (screen_width - window_width) // 2
        y = (screen_height - window_height) // 2
        
        self.setGeometry(x, y, window_width, window_height)
        
        # Set minimum size for resizing
        self.setMinimumSize(800, 600)
    
    def setup_ui(self):
        """Setup the main user interface layout."""
        self.setWindowTitle("DataWizrd v2.0 - Intelligent Data Preprocessing & EDA")
        
        # Set dynamic window size based on screen
        self.setup_window_size()
        
        # Create central widget with splitter layout
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # Main horizontal splitter
        main_splitter = QSplitter(Qt.Orientation.Horizontal)
        main_layout = QHBoxLayout(central_widget)
        main_layout.addWidget(main_splitter)
        main_layout.setContentsMargins(4, 4, 4, 4)
        
        # Create sidebar (left panel)
        self.sidebar = Sidebar()
        self.sidebar.setMinimumWidth(250)
        self.sidebar.setMaximumWidth(350)
        self.sidebar.setSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Expanding)
        main_splitter.addWidget(self.sidebar)
        
        # Create main content area (right panel)
        self.setup_main_content()
        main_splitter.addWidget(self.main_content)
        
        # Set splitter proportions dynamically
        total_width = self.width() - 20  # Account for margins
        sidebar_width = min(300, max(250, total_width // 4))  # 25% with limits
        content_width = total_width - sidebar_width
        main_splitter.setSizes([sidebar_width, content_width])
        main_splitter.setChildrenCollapsible(False)
        
        # Set stretch factors to prevent overlap
        main_splitter.setStretchFactor(0, 0)  # Sidebar doesn't stretch
        main_splitter.setStretchFactor(1, 1)  # Content area stretches
    
    def setup_main_content(self):
        """Setup the main content area with tabs."""
        self.main_content = QWidget()
        content_layout = QVBoxLayout(self.main_content)
        content_layout.setContentsMargins(0, 0, 0, 0)
        
        # Create tab widget
        self.tab_widget = QTabWidget()
        self.tab_widget.setTabsClosable(False)
        self.tab_widget.setMovable(True)
        self.tab_widget.setUsesScrollButtons(True)  # Make tabs scrollable
        self.tab_widget.setElideMode(Qt.TextElideMode.ElideRight)  # Elide long tab names
        content_layout.addWidget(self.tab_widget)
        
        # Create and add tabs
        self.dataset_tab = DatasetTab()
        self.dashboard_tab = DashboardTab()
        self.info_tab = InfoTab()
        self.cleaning_tab = CleaningTab()
        self.query_tab = QueryTab()
        
        # Add tabs to widget
        self.tab_widget.addTab(self.dataset_tab, "📊 Dataset")
        self.tab_widget.addTab(self.dashboard_tab, "📈 Dashboard") 
        self.tab_widget.addTab(self.info_tab, "ℹ️ Dataset Info")
        self.tab_widget.addTab(self.cleaning_tab, "🧹 Cleaning Assistant")
        self.tab_widget.addTab(self.query_tab, "🔍 Query")
        
        # Set dataset tab as default
        self.tab_widget.setCurrentIndex(0)
    
    def setup_menu_bar(self):
        """Setup the application menu bar."""
        menubar = self.menuBar()
        
        # File menu
        file_menu = menubar.addMenu('File')
        
        # Load CSV action
        load_action = QAction('Load CSV...', self)
        load_action.setShortcut('Ctrl+O')
        load_action.triggered.connect(lambda: self.load_csv_file())
        file_menu.addAction(load_action)
        
        file_menu.addSeparator()
        
        # Export action
        export_action = QAction('Export Selected Data...', self)
        export_action.setShortcut('Ctrl+E')
        export_action.triggered.connect(lambda: self.export_data())
        file_menu.addAction(export_action)
        
        file_menu.addSeparator()
        
        # Exit action
        exit_action = QAction('Exit', self)
        exit_action.setShortcut('Ctrl+Q')
        exit_action.triggered.connect(self.close)
        file_menu.addAction(exit_action)
        
        # Analysis menu
        analysis_menu = menubar.addMenu('Analysis')
        
        # Run analysis action
        analyze_action = QAction('Run Feature Analysis', self)
        analyze_action.setShortcut('Ctrl+R')
        analyze_action.triggered.connect(lambda: self.run_analysis())
        analysis_menu.addAction(analyze_action)
        
        # Generate plots action
        plots_action = QAction('Generate Plots', self)
        plots_action.setShortcut('Ctrl+P')
        plots_action.triggered.connect(lambda: self.generate_plots())
        analysis_menu.addAction(plots_action)
        
        # Help menu
        help_menu = menubar.addMenu('Help')
        
        # About action
        about_action = QAction('About DataWizrd', self)
        about_action.triggered.connect(lambda: self.show_about())
        help_menu.addAction(about_action)
    
    def setup_status_bar(self):
        """Setup the status bar."""
        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)
        
        # Progress bar for operations
        self.progress_bar = QProgressBar()
        self.progress_bar.setVisible(False)
        self.progress_bar.setFixedWidth(200)
        self.status_bar.addPermanentWidget(self.progress_bar)
        
        # Status label
        self.status_label = QLabel("Ready")
        self.status_bar.addWidget(self.status_label)
    
    def connect_signals(self):
        """Connect all component signals."""
        # Sidebar signals
        self.sidebar.load_file_requested.connect(self.load_csv_file)
        self.sidebar.analysis_requested.connect(self.run_analysis)
        self.sidebar.export_requested.connect(self.export_data)
        self.sidebar.feature_selection_changed.connect(self.on_feature_selection_changed)
        
        # Dashboard signals
        self.dashboard_tab.plots_refresh_requested.connect(self.generate_plots)
        
        # Tab signals
        self.cleaning_tab.cleaning_action_requested.connect(self.apply_cleaning_action)
        self.query_tab.query_requested.connect(self.process_query)
    
    def set_initial_state(self):
        """Set the initial state of the application."""
        self.set_controls_enabled(False)
        self.status_label.setText("Load a CSV file to begin")
    
    def set_controls_enabled(self, enabled: bool):
        """Enable or disable controls based on data availability."""
        self.sidebar.set_analysis_enabled(enabled)
        self.sidebar.set_export_enabled(enabled)
        
        # Update tab availability
        for i in range(1, self.tab_widget.count()):  # Skip dataset tab
            self.tab_widget.setTabEnabled(i, enabled)
    
    @pyqtSlot()
    def load_csv_file(self):
        """Handle CSV file loading."""
        file_path, _ = QFileDialog.getOpenFileName(
            self, 
            "Open CSV File", 
            "", 
            "CSV Files (*.csv);;All Files (*)"
        )
        
        if file_path:
            self.load_data_with_worker(file_path)
    
    def load_data_with_worker(self, file_path: str):
        """Load data using worker thread."""
        # Show progress
        self.progress_bar.setVisible(True)
        self.progress_bar.setValue(0)
        self.status_label.setText("Loading CSV file...")
        
        # Create and start worker
        self.data_worker = DataWorker('load', file_path=file_path)
        self.data_worker.progress.connect(self.progress_bar.setValue)
        self.data_worker.status.connect(self.status_label.setText)
        self.data_worker.finished.connect(self.on_data_loaded)
        self.data_worker.error.connect(self.on_worker_error)
        self.data_worker.start()
    
    @pyqtSlot(dict)
    def on_data_loaded(self, result):
        """Handle successful data loading."""
        if result.get('success'):
            self.data_manager = result['data_manager']
            
            # Update UI components
            self.update_ui_after_data_load()
            
            # Auto-generate plots
            self.generate_plots()
            
            # Enable controls
            self.set_controls_enabled(True)
            
            self.status_label.setText(f"Loaded: {self.data_manager.file_info['name']}")
        
        self.progress_bar.setVisible(False)
    
    def update_ui_after_data_load(self):
        """Update UI components after data is loaded."""
        # Update sidebar
        self.sidebar.update_data_info(self.data_manager.get_file_info())
        # Populate dropdowns with column names
        self.sidebar.populate_target_columns(list(self.data_manager.df.columns))
        self.sidebar.populate_feature_list(list(self.data_manager.df.columns))
        self.dashboard_tab.update_target_columns(list(self.data_manager.df.columns))
        
        # Update dataset tab
        preview_data = self.data_manager.get_preview_data()
        self.dataset_tab.update_data_preview(preview_data)
        
        # Update info tab
        self.info_tab.update_dataset_info(
            self.data_manager.get_file_info(),
            self.data_manager.get_column_info()
        )
    
    @pyqtSlot(str)
    def run_analysis(self, target_column: str = None):
        """Run feature analysis with specified target."""
        if self.data_manager.df is None:
            self.show_warning("No data loaded", "Please load a CSV file first.")
            return
        
        # Get target column from sidebar if not provided
        if target_column is None:
            target_column = self.sidebar.get_selected_target()
        
        if not target_column:
            self.show_warning("No target selected", "Please select a target column for analysis.")
            return
        
        # Show progress
        self.progress_bar.setVisible(True)
        self.progress_bar.setValue(0)
        self.status_label.setText("Running analysis...")
        
        # Create and start analysis worker
        self.analysis_worker = AnalysisWorker(
            self.data_manager.df, 
            target_column, 
            'full'
        )
        self.analysis_worker.progress.connect(self.progress_bar.setValue)
        self.analysis_worker.status.connect(self.status_label.setText)
        self.analysis_worker.finished.connect(self.on_analysis_finished)
        self.analysis_worker.error.connect(self.on_worker_error)
        self.analysis_worker.start()
    
    @pyqtSlot(dict)
    def on_analysis_finished(self, results):
        """Handle completed analysis."""
        self.current_analysis_results = results
        
        # Update feature importance in sidebar
        if 'feature_analysis' in results:
            feature_scores = results['feature_analysis'].get('scores', {})
            self.sidebar.update_feature_importance(feature_scores)
        
        # Update dashboard with results
        self.dashboard_tab.update_analysis_results(results)
        
        # Update cleaning assistant
        if 'cleaning_analysis' in results:
            self.cleaning_tab.update_cleaning_suggestions(results['cleaning_analysis'])
        
        # Update dataset tab with EDA
        if 'eda_summary' in results:
            self.dataset_tab.update_eda_summary(results['eda_summary'])
        
        self.progress_bar.setVisible(False)
        self.status_label.setText("Analysis complete")
        
        # Switch to dashboard to show results
        self.tab_widget.setCurrentIndex(1)
    
    @pyqtSlot()
    def generate_plots(self):
        """Generate visualization plots."""
        if self.data_manager.df is None:
            return
        
        # Show progress
        self.progress_bar.setVisible(True)
        self.progress_bar.setValue(0)
        self.status_label.setText("Generating plots...")
        
        # Create and start plot worker
        self.plot_worker = PlotWorker(self.data_manager.df)
        self.plot_worker.progress.connect(self.progress_bar.setValue)
        self.plot_worker.status.connect(self.status_label.setText)
        self.plot_worker.finished.connect(self.on_plots_generated)
        self.plot_worker.error.connect(self.on_worker_error)
        self.plot_worker.start()
    
    @pyqtSlot(dict)
    def on_plots_generated(self, plot_data):
        """Handle generated plots."""
        # Update dashboard with plot data
        self.dashboard_tab.update_plots(plot_data)
        
        # Update dataset tab with histograms
        if 'histograms' in plot_data:
            self.dataset_tab.update_plots(plot_data['histograms'])
        
        self.progress_bar.setVisible(False)
        self.status_label.setText("Plots generated")
    
    @pyqtSlot()
    def export_data(self):
        """Export selected data to CSV."""
        if self.data_manager.df is None:
            self.show_warning("No data loaded", "Please load a CSV file first.")
            return
        
        # Get selected features and row count
        selected_features = self.sidebar.get_selected_features()
        max_rows = self.sidebar.get_selected_row_count()
        
        if not selected_features:
            self.show_warning("No features selected", "Please select at least one feature to export.")
            return
        
        # Get save path
        save_path, _ = QFileDialog.getSaveFileName(
            self,
            "Save CSV File",
            "cleaned_data.csv",
            "CSV Files (*.csv);;All Files (*)"
        )
        
        if save_path:
            success = self.data_manager.export_to_csv(save_path, selected_features, max_rows)
            if success:
                self.show_info("Export Complete", f"Data exported successfully to:\n{save_path}")
            else:
                self.show_warning("Export Failed", "Failed to export data. Please check the file path and permissions.")
    
    @pyqtSlot(list)
    def on_feature_selection_changed(self, selected_features):
        """Handle changes in feature selection."""
        # Update preview in dataset tab if needed
        if hasattr(self, 'dataset_tab'):
            preview_data = self.data_manager.get_selected_data(selected_features, 100)
            # Could update preview here if desired
            pass
    
    @pyqtSlot(dict)
    def apply_cleaning_action(self, action):
        """Apply a cleaning action to the data."""
        if self.data_manager.df is None:
            return
        
        # This would typically apply the cleaning action
        # For now, just show a message
        self.status_label.setText(f"Applied: {action.get('description', 'Unknown action')}")
    
    @pyqtSlot(str)
    def process_query(self, query):
        """Process a natural language query."""
        # This would implement NLP query processing
        # For now, just show a message
        self.status_label.setText(f"Processing query: {query[:50]}...")
    
    @pyqtSlot(str)
    def on_worker_error(self, error_message):
        """Handle worker thread errors."""
        self.progress_bar.setVisible(False)
        self.status_label.setText("Error occurred")
        self.show_warning("Operation Failed", error_message)
    
    def show_warning(self, title: str, message: str):
        """Show a warning message box."""
        msg_box = QMessageBox(self)
        msg_box.setIcon(QMessageBox.Icon.Warning)
        msg_box.setWindowTitle(title)
        msg_box.setText(message)
        msg_box.exec()
    
    def show_info(self, title: str, message: str):
        """Show an information message box."""
        msg_box = QMessageBox(self)
        msg_box.setIcon(QMessageBox.Icon.Information)
        msg_box.setWindowTitle(title)
        msg_box.setText(message)
        msg_box.exec()
    
    @pyqtSlot()
    def show_about(self):
        """Show about dialog."""
        about_text = """
        <h2>DataWizrd v2.0</h2>
        <p>Intelligent Data Preprocessing & EDA Assistant</p>
        <p>A modern tool for rapid data exploration, cleaning, and feature analysis.</p>
        <br>
        <p><b>Features:</b></p>
        <ul>
        <li>Automated feature importance analysis</li>
        <li>AI-powered data cleaning suggestions</li>
        <li>Interactive visualizations</li>
        <li>Natural language querying</li>
        <li>Efficient large dataset handling</li>
        </ul>
        <br>
        <p>Built with PyQt6 and modern Python data science libraries.</p>
        """
        
        msg_box = QMessageBox(self)
        msg_box.setIcon(QMessageBox.Icon.Information)
        msg_box.setWindowTitle("About DataWizrd")
        msg_box.setText(about_text)
        msg_box.exec()
    
    def closeEvent(self, event):
        """Handle application close event."""
        # Stop any running workers
        if self.analysis_worker and self.analysis_worker.isRunning():
            self.analysis_worker.terminate()
            self.analysis_worker.wait()
        
        if self.plot_worker and self.plot_worker.isRunning():
            self.plot_worker.terminate()
            self.plot_worker.wait()
        
        if self.data_worker and self.data_worker.isRunning():
            self.data_worker.terminate()
            self.data_worker.wait()
        
        event.accept()
    
    def resizeEvent(self, event):
        """Handle window resize to maintain responsive layout."""
        super().resizeEvent(event)
        
        # Update splitter sizes when window is resized
        if hasattr(self, 'sidebar') and hasattr(self, 'main_content'):
            # Get the main splitter
            for widget in self.centralWidget().findChildren(QSplitter):
                total_width = widget.width()
                sidebar_width = min(350, max(250, total_width // 4))  # 25% with limits
                content_width = total_width - sidebar_width
                
                # Only update if the new sizes are reasonable
                if content_width > 400:  # Ensure content area has minimum width
                    widget.setSizes([sidebar_width, content_width])
                break
