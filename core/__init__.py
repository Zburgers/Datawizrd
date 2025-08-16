"""DataWizrd v2.0 - Core Module

This module contains the core data processing and analysis components.
"""

from .data_manager import DataManager
from .feature_analyzer import FeatureAnalyzer
from .cleaning_assistant import CleaningAssistant

__all__ = ['DataManager', 'FeatureAnalyzer', 'CleaningAssistant']
