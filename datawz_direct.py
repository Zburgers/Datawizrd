import sys
import pandas as pd
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QLabel, QFileDialog, QTableWidget, QTableWidgetItem,
    QComboBox, QTabWidget, QTextEdit, QSlider, QCheckBox, QScrollArea,
    QGridLayout, QHeaderView, QMessageBox
)
from PyQt6.QtCore import Qt, QThread, pyqtSignal
from PyQt6.QtGui import QFont

# Matplotlib integration for plotting
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure
import matplotlib.pyplot as plt

# Scikit-learn for Random Forest
try:
    from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor
    from sklearn.preprocessing import LabelEncoder
    SKLEARN_AVAILABLE = True
except ImportError:
    SKLEARN_AVAILABLE = False

# --- Worker Thread for Plots ---
class PlotWorker(QThread):
    """Generates plot data in the background right after loading a file."""
    finished = pyqtSignal(dict)

    def __init__(self, df):
        super().__init__()
        self.df = df

    def run(self):
        plot_data = {}
        numeric_df = self.df.select_dtypes(include=['number'])
        for col in numeric_df.columns:
            plot_data[col] = self.df[col].dropna().tolist()
        self.finished.emit(plot_data)

# --- Worker Thread for Analysis ---
class AnalysisWorker(QThread):
    """
    Runs data analysis in a background thread to prevent the GUI from freezing.
    Emits signals with the results when finished.
    """
    finished = pyqtSignal(dict)
    error = pyqtSignal(str)

    def __init__(self, df, target_column):
        super().__init__()
        self.df = df
        self.target_column = target_column

    def run(self):
        """The main work of the thread."""
        try:
            results = {}
            
            # --- 1. EDA Summary ---
            numeric_df = self.df.select_dtypes(include=['number'])
            
            # FIX: Check if numeric_df is empty before describing
            if not numeric_df.empty:
                description = numeric_df.describe().to_string()
            else:
                description = "No numeric columns to describe."

            from io import StringIO
            buffer = StringIO()
            self.df.info(buf=buffer)
            info_str = buffer.getvalue()
            results['summary'] = f"--- Dataset Info ---\n{info_str}\n\n--- Numeric Column Statistics ---\n{description}"

            # --- 2. Feature Scores (Random Forest) ---
            if not SKLEARN_AVAILABLE:
                self.error.emit("Scikit-learn is not installed. Please run 'pip install scikit-learn'.")
                results['scores'] = {}
                self.finished.emit(results)
                return

            df_copy = self.df.copy()
            
            # Preprocessing for the model
            for col in df_copy.columns:
                if df_copy[col].dtype == 'object':
                    df_copy[col] = LabelEncoder().fit_transform(df_copy[col].astype(str))
            df_copy.fillna(df_copy.mean(), inplace=True)
            
            if self.target_column not in df_copy.columns:
                self.error.emit(f"Target column '{self.target_column}' not found after preprocessing.")
                return

            X = df_copy.drop(self.target_column, axis=1)
            y = df_copy[self.target_column]
            
            # Determine problem type (classification or regression)
            if y.nunique() / len(y) < 0.1 and y.nunique() < 50:
                model = RandomForestClassifier(n_estimators=100, random_state=42, n_jobs=-1)
            else:
                model = RandomForestRegressor(n_estimators=100, random_state=42, n_jobs=-1)
            
            model.fit(X, y)
            
            scores = {feature: importance for feature, importance in zip(X.columns, model.feature_importances_)}
            results['scores'] = scores

            self.finished.emit(results)
        except Exception as e:
            self.error.emit(f"An error occurred during analysis: {e}")


# --- Main Application Window ---
class CsvFeatureSelectorApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("CSV Quick Feature Selector")
        self.setGeometry(100, 100, 1400, 800)
        self.df = None
        self.analysis_results = {}

        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QHBoxLayout(central_widget)

        left_panel = QWidget()
        left_layout = QVBoxLayout(left_panel)
        left_panel.setFixedWidth(350)

        right_panel = QWidget()
        right_layout = QVBoxLayout(right_panel)

        main_layout.addWidget(left_panel)
        main_layout.addWidget(right_panel)
        
        self._create_left_panel(left_layout)
        self._create_right_panel(right_layout)
        self.apply_stylesheet()

    def _create_left_panel(self, layout):
        """Creates and adds all control widgets to the left panel."""
        layout.addWidget(self.create_styled_label("1. Upload CSV File"))
        self.load_button = QPushButton("Load CSV File")
        self.load_button.clicked.connect(self.load_csv)
        self.file_label = QLabel("No file loaded.")
        self.file_label.setWordWrap(True)
        layout.addWidget(self.load_button)
        layout.addWidget(self.file_label)

        layout.addWidget(self.create_styled_label("2. Select Target & Analyze"))
        self.target_combo = QComboBox()
        self.analyze_button = QPushButton("Generate EDA & Feature Scores")
        self.analyze_button.clicked.connect(self.run_analysis)
        layout.addWidget(self.target_combo)
        layout.addWidget(self.analyze_button)

        layout.addWidget(self.create_styled_label("3. Select Features"))
        self.feature_scroll_area = QScrollArea()
        self.feature_scroll_area.setWidgetResizable(True)
        self.feature_widget = QWidget()
        self.feature_layout = QVBoxLayout(self.feature_widget)
        self.feature_layout.setAlignment(Qt.AlignmentFlag.AlignTop)
        self.feature_scroll_area.setWidget(self.feature_widget)
        layout.addWidget(self.feature_scroll_area)

        layout.addWidget(self.create_styled_label("4. Download Cleaned Data"))
        row_slider_layout = QHBoxLayout()
        self.row_slider = QSlider(Qt.Orientation.Horizontal)
        self.row_slider.valueChanged.connect(self.update_row_label)
        self.row_label = QLabel("Rows: 0")
        row_slider_layout.addWidget(self.row_slider)
        row_slider_layout.addWidget(self.row_label)
        layout.addLayout(row_slider_layout)
        
        self.download_button = QPushButton("Download as CSV")
        self.download_button.clicked.connect(self.download_csv)
        layout.addWidget(self.download_button)

        self.set_controls_enabled(False)

    def _create_right_panel(self, layout):
        """Creates the tabbed interface for data display."""
        self.tabs = QTabWidget()
        self.table_widget = QTableWidget()
        self.tabs.addTab(self.table_widget, "Data Preview")
        self.summary_text = QTextEdit()
        self.summary_text.setReadOnly(True)
        self.summary_text.setFont(QFont("Courier New", 10))
        self.tabs.addTab(self.summary_text, "EDA Summary")
        self.plot_scroll_area = QScrollArea()
        self.plot_scroll_area.setWidgetResizable(True)
        plot_widget = QWidget()
        self.plot_layout = QVBoxLayout(plot_widget)
        self.plot_scroll_area.setWidget(plot_widget)
        self.tabs.addTab(self.plot_scroll_area, "Plots")
        layout.addWidget(self.tabs)

    def create_styled_label(self, text):
        label = QLabel(text)
        font = label.font()
        font.setBold(True)
        font.setPointSize(12)
        label.setFont(font)
        return label

    def set_controls_enabled(self, enabled):
        self.target_combo.setEnabled(enabled)
        self.analyze_button.setEnabled(enabled)
        self.download_button.setEnabled(enabled)
        self.row_slider.setEnabled(enabled)

    def load_csv(self):
        """Opens a file dialog to load a CSV and populates the UI."""
        file_path, _ = QFileDialog.getOpenFileName(self, "Open CSV", "", "CSV Files (*.csv)")
        if file_path:
            try:
                self.df = pd.read_csv(file_path, low_memory=False)
                self.file_label.setText(file_path.split('/')[-1])
                
                self.populate_table()
                self.populate_target_combo()
                self.setup_row_slider()
                self.update_feature_list()
                self.set_controls_enabled(True)
                
                # NEW: Asynchronously generate plots right away
                self.run_plot_generation()

            except Exception as e:
                self.show_error_message(f"Failed to load file: {e}")

    def populate_table(self):
        if self.df is None: return
        df_preview = self.df.head(100)
        self.table_widget.setRowCount(df_preview.shape[0])
        self.table_widget.setColumnCount(df_preview.shape[1])
        self.table_widget.setHorizontalHeaderLabels(df_preview.columns)
        for i, row in enumerate(df_preview.itertuples(index=False)):
            for j, value in enumerate(row):
                self.table_widget.setItem(i, j, QTableWidgetItem(str(value)))
        self.table_widget.resizeColumnsToContents()
        self.table_widget.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Interactive)

    def populate_target_combo(self):
        self.target_combo.clear()
        if self.df is not None:
            self.target_combo.addItems(self.df.columns)

    def setup_row_slider(self):
        if self.df is not None:
            num_rows = len(self.df)
            self.row_slider.setRange(1, num_rows)
            self.row_slider.setValue(num_rows)
            self.update_row_label(num_rows)

    def update_row_label(self, value):
        self.row_label.setText(f"Rows: {value}")

    def run_plot_generation(self):
        """Starts the background thread for plot generation."""
        if self.df is None: return
        self.plot_worker = PlotWorker(self.df)
        self.plot_worker.finished.connect(self.populate_plots)
        self.plot_worker.start()

    def run_analysis(self):
        """Starts the background thread for data analysis."""
        if self.df is None: return
        target_column = self.target_combo.currentText()
        self.analyze_button.setText("Analyzing...")
        self.analyze_button.setEnabled(False)
        self.analysis_worker = AnalysisWorker(self.df, target_column)
        self.analysis_worker.finished.connect(self.on_analysis_finished)
        self.analysis_worker.error.connect(self.on_analysis_error)
        self.analysis_worker.start()

    def on_analysis_error(self, error_message):
        """Handles errors from the analysis worker."""
        self.show_error_message(error_message)
        self.analyze_button.setText("Generate EDA & Feature Scores")
        self.analyze_button.setEnabled(True)

    def on_analysis_finished(self, results):
        """Handles the results from the analysis worker thread."""
        self.analysis_results = results
        self.summary_text.setText(results.get('summary', ''))
        self.update_feature_list(results.get('scores', {}))
        self.analyze_button.setText("Generate EDA & Feature Scores")
        self.analyze_button.setEnabled(True)
        self.tabs.setCurrentIndex(1)

    def update_feature_list(self, scores=None):
        """Creates or updates the checklist of features."""
        for i in reversed(range(self.feature_layout.count())): 
            widget = self.feature_layout.itemAt(i).widget()
            if widget is not None:
                widget.setParent(None)
        
        if self.df is None: return
        all_features = self.df.columns
        target_column = self.target_combo.currentText()

        for feature in all_features:
            if scores:
                if feature == target_column: continue
                score = scores.get(feature)
                if score is not None:
                    cb = QCheckBox(f"{feature} ({score:.3f})")
                    cb.setChecked(score > 0.05) # Heuristic check
                else:
                    cb = QCheckBox(f"{feature} (N/A)")
                    cb.setChecked(False)
            else:
                cb = QCheckBox(feature)
                cb.setChecked(True)
            self.feature_layout.addWidget(cb)

    def populate_plots(self, plot_data):
        """Generates and displays histograms for numeric columns."""
        for i in reversed(range(self.plot_layout.count())): 
            widget = self.plot_layout.itemAt(i).widget()
            if widget is not None:
                widget.setParent(None)

        plt.style.use('seaborn-v0_8-whitegrid')
        for col, data in plot_data.items():
            fig = Figure(figsize=(5, 4), dpi=100)
            canvas = FigureCanvas(fig)
            ax = fig.add_subplot(111)
            ax.hist(data, bins='auto', color='#007acc', alpha=0.7)
            ax.set_title(f'Distribution of {col}', fontsize=10)
            ax.tick_params(axis='both', which='major', labelsize=8)
            fig.tight_layout()
            self.plot_layout.addWidget(canvas)

    def download_csv(self):
        """Saves the selected data to a new CSV file."""
        if self.df is None: return
        selected_features = []
        for i in range(self.feature_layout.count()):
            cb = self.feature_layout.itemAt(i).widget()
            if cb and cb.isChecked():
                feature_name = cb.text().split(' (')[0]
                selected_features.append(feature_name)
        
        if self.analysis_results:
            target_column = self.target_combo.currentText()
            if target_column and target_column not in selected_features:
                selected_features.append(target_column)

        if not selected_features:
            self.show_error_message("No features selected.")
            return

        num_rows = self.row_slider.value()
        final_df = self.df[selected_features].head(num_rows)
        save_path, _ = QFileDialog.getSaveFileName(self, "Save CSV", "cleaned_data.csv", "CSV Files (*.csv)")
        if save_path:
            try:
                final_df.to_csv(save_path, index=False)
                msg_box = QMessageBox()
                msg_box.setIcon(QMessageBox.Icon.Information)
                msg_box.setText(f"File saved successfully to:\n{save_path}")
                msg_box.setWindowTitle("Success")
                msg_box.exec()
            except Exception as e:
                self.show_error_message(f"Error saving file: {e}")

    def show_error_message(self, message):
        msg_box = QMessageBox()
        msg_box.setIcon(QMessageBox.Icon.Warning)
        msg_box.setText(message)
        msg_box.setWindowTitle("Error")
        msg_box.exec()

    def apply_stylesheet(self):
        self.setStyleSheet("""
            QWidget { font-size: 14px; background-color: #f0f0f0; color: #333; }
            QMainWindow { background-color: #e8e8e8; }
            QPushButton { background-color: #0078d7; color: white; border: none; padding: 8px 16px; border-radius: 4px; }
            QPushButton:hover { background-color: #005a9e; }
            QPushButton:disabled { background-color: #a0a0a0; }
            QComboBox, QTextEdit, QTableWidget, QScrollArea { background-color: #ffffff; border: 1px solid #ccc; border-radius: 4px; }
            QTabWidget::pane { border-top: 2px solid #0078d7; }
            QTabBar::tab { background: #e1e1e1; padding: 10px; border-top-left-radius: 4px; border-top-right-radius: 4px; }
            QTabBar::tab:selected { background: #0078d7; color: white; }
            QLabel { background-color: transparent; }
            QHeaderView::section { background-color: #f0f0f0; padding: 4px; border: 1px solid #d0d0d0; font-weight: bold; }
        """)

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = CsvFeatureSelectorApp()
    window.show()
    sys.exit(app.exec())
