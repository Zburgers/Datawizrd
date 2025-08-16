# 

```
██████╗  █████╗ ████████╗ █████╗ ██╗    ██╗██╗███████╗██████╗ ██████╗ 
██╔══██╗██╔══██╗╚══██╔══╝██╔══██╗██║    ██║██║╚══███╔╝██╔══██╗██╔══██╗
██║  ██║███████║   ██║   ███████║██║ █╗ ██║██║  ███╔╝ ██████╔╝██║  ██║
██║  ██║██╔══██║   ██║   ██╔══██║██║███╗██║██║ ███╔╝  ██╔══██╗██║  ██║
██████╔╝██║  ██║   ██║   ██║  ██║╚███╔███╔╝██║███████╗██║  ██║██████╔╝
╚═════╝ ╚═╝  ╚═╝   ╚═╝   ╚═╝  ╚═╝ ╚══╝╚══╝ ╚═╝╚══════╝╚═╝  ╚═╝╚═════╝ 
```

<div align="center">

## <img src="https://img.shields.io/badge/Version-2.0-blue?style=for-the-badge" alt="Version"> <img src="https://img.shields.io/badge/Status-Beta-orange?style=for-the-badge" alt="Status"> <img src="https://img.shields.io/badge/Python-3.8+-green?style=for-the-badge&logo=python" alt="Python"> <img src="https://img.shields.io/badge/License-MIT-red?style=for-the-badge" alt="License">

### 🧙‍♂️ *An Intelligent Data Preprocessing & EDA Assistant*

**Transform your data analysis workflow with modern UI, automated insights, and intelligent feature analysis**

</div>

---

## 🌟 **What DataWizrd Can Help You With**

<table>
<tr>
<td width="50%">

### 📊 **Data Exploration & Analysis**
- **Smart CSV Loading** with automatic chunking for large files
- **Interactive Feature Importance** analysis using Random Forest
- **Dynamic Correlation Analysis** with intelligent fallbacks
- **Comprehensive Data Metrics** and quality assessment
- **Real-time Histograms** and distribution visualizations

</td>
<td width="50%">

### 🎨 **Modern User Experience**
- **Responsive Dark Theme** that adapts to any screen size
- **Scrollable Interface** for datasets with hundreds of features
- **Progress Indicators** for long-running operations
- **Tabbed Organization** for clean workflow management
- **Feature Cards** with visual importance rankings

</td>
</tr>
</table>

### 🚀 **Perfect For:**
- **Students** learning data science and machine learning
- **Researchers** performing exploratory data analysis
- **Data Analysts** preprocessing datasets for modeling
- **Anyone** who wants to understand their data quickly and intuitively

---

## 🛠️ **Quick Start Guide**

### **Prerequisites**
```bash
Python 3.8+ installed on your system
```

### **Installation**

1. **Clone the repository:**
```bash
git clone https://github.com/Zburgers/Datawizrd.git
cd Datawizrd
```

2. **Install dependencies:**
```bash
pip install -r requirements.txt
```

3. **Run DataWizrd:**
```bash
python main.py
```

### **Basic Usage**

1. **Load Your Data**: Click "Load CSV File" in the sidebar
2. **Select Target**: Choose your target variable from the dropdown
3. **Run Analysis**: Click "🔍 Run Analysis" to generate feature importance
4. **Explore Dashboard**: View visualizations and insights in the Dashboard tab
5. **Export Results**: Select features and export your preprocessed data

---

## 📱 **Application Features**

<div align="center">

| **Tab** | **Purpose** | **Status** |
|---------|-------------|------------|
| 🗂️ **Dataset** | Data preview with histograms | ✅ **Complete** |
| 📈 **Dashboard** | Analysis overview with metrics | ✅ **Complete** |
| 🧹 **Cleaning Assistant** | Automated data cleaning suggestions | 🔄 **In Progress** |
| 🔍 **Query** | Natural language data queries | 🔄 **In Progress** |

</div>

### **Core Components:**
- **Intelligent Sidebar**: Scrollable controls with file info, target selection, and feature management
- **Feature Importance Cards**: Visual ranking system with progress bars and detailed scores
- **Responsive Dashboard**: Adaptive visualizations that work with any dataset type
- **Background Processing**: Non-blocking analysis using worker threads

---

## ⚠️ **Incomplete Features**

While DataWizrd v2.0 provides a solid foundation for data analysis, some advanced features are still in development:

### 🔄 **Currently Limited:**
- **Data Cleaning Assistant**: UI structure exists but automated suggestions not yet implemented
- **Natural Language Queries**: Tab created but NLQ processing needs development
- **Advanced Visualizations**: Basic plots work, but complex statistical charts pending
- **Export Formats**: Currently supports CSV only, additional formats planned

### 🚫 **Not Yet Available:**
- **AI-Powered Insights**: Requires API integration (planned for v2.1)
- **Automated Data Fixes**: One-click cleaning solutions in development
- **Advanced ML Models**: Currently limited to Random Forest for feature importance

---

## 🚀 **Future Roadmap**

### **v2.1 - AI Integration (Planned)**
- 🤖 **API Key Support** for GPT/Claude integration
- 🧠 **Intelligent Data Analysis** with automated insights
- 🔧 **AI-Powered Cleaning** suggestions and fixes
- 📝 **Natural Language Queries** for intuitive data exploration

### **v2.2 - Advanced Analytics (Planned)**
- 📊 **Statistical Testing Suite** with automated hypothesis testing
- 🎯 **Model Recommendation Engine** based on data characteristics
- 📈 **Advanced Visualizations** including interactive plots
- 🔄 **Data Pipeline Builder** for reproducible workflows

### **v3.0 - Enterprise Features (Vision)**
- ☁️ **Cloud Integration** for remote data sources
- 👥 **Collaboration Tools** for team-based analysis
- 🔒 **Enhanced Security** for sensitive datasets
- 📱 **Web Interface** for cross-platform accessibility

---

## 🤝 **Contributing to DataWizrd**

We welcome contributions from the community! Whether you're fixing bugs, adding features, or improving documentation, your help makes DataWizrd better for everyone.

### **🎯 Priority Areas for Contribution:**
1. **AI Integration**: Help implement natural language query processing
2. **Data Cleaning**: Develop automated cleaning suggestion algorithms
3. **Visualizations**: Add more chart types and interactive features
4. **Testing**: Create unit tests and integration tests
5. **Documentation**: Improve user guides and API documentation

### **📝 Quick Contribution Guide:**

#### **1. Set Up Development Environment**
```bash
# Fork the repository on GitHub
git clone https://github.com/YOUR_USERNAME/Datawizrd.git
cd Datawizrd

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install development dependencies
pip install -r requirements.txt
```

#### **2. Make Your Changes**
```bash
# Create a new branch for your feature
git checkout -b feature/your-feature-name

# Make your changes and test them
python main.py

# Ensure your code follows the project structure:
# - core/ : Data management logic
# - ui/ : User interface components
# - workers/ : Background processing
# - utils/ : Helper functions
```

#### **3. Submit Your Contribution**
```bash
# Commit your changes
git add .
git commit -m "Add: Description of your changes"

# Push to your fork
git push origin feature/your-feature-name

# Create a Pull Request on GitHub with:
# - Clear description of changes
# - Screenshots if UI-related
# - Test instructions
```

#### **🧪 Testing Guidelines**
- Test with various CSV file sizes and structures
- Verify UI responsiveness on different screen sizes
- Check that background processes don't freeze the interface
- Ensure error handling works gracefully

#### **💡 Code Style**
- Follow PEP 8 for Python code formatting
- Use type hints where appropriate
- Add docstrings for new functions and classes
- Keep the PyQt6 signal-slot pattern for UI interactions

---

## 📄 **License & Support**

<div align="center">

**DataWizrd** is released under the **MIT License**

[![GitHub Issues](https://img.shields.io/github/issues/Zburgers/Datawizrd?style=flat-square)](https://github.com/Zburgers/Datawizrd/issues)
[![GitHub Stars](https://img.shields.io/github/stars/Zburgers/Datawizrd?style=flat-square)](https://github.com/Zburgers/Datawizrd/stargazers)
[![GitHub Forks](https://img.shields.io/github/forks/Zburgers/Datawizrd?style=flat-square)](https://github.com/Zburgers/Datawizrd/network)

**Found a bug?** [Open an issue](https://github.com/Zburgers/Datawizrd/issues/new) • **Have a feature request?** [Start a discussion](https://github.com/Zburgers/Datawizrd/discussions)

**⭐ Star this repository if DataWizrd helps your data analysis workflow!**

</div>

---

<div align="center">

*Built with ❤️ using PyQt6, pandas, and scikit-learn*

**[📚 Documentation](https://github.com/Zburgers/Datawizrd/wiki)** • **[🐛 Report Bug](https://github.com/Zburgers/Datawizrd/issues)** • **[💡 Request Feature](https://github.com/Zburgers/Datawizrd/issues)**

</div>
