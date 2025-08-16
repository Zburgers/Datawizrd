"""DataWizrd v2.0 - UI Components

This module contains all UI component widgets.
"""

from .sidebar import Sidebar
from .dataset_tab import DatasetTab
from .dashboard_tab import DashboardTab
from .info_tab import InfoTab
from .cleaning_tab import CleaningTab
from .query_tab import QueryTab

__all__ = [
    'Sidebar',
    'DatasetTab', 
    'DashboardTab',
    'InfoTab',
    'CleaningTab',
    'QueryTab'
]
