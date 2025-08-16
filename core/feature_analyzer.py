"""
DataWizrd v2.0 - Feature Analysis Engine

This module handles feature importance analysis using machine learning models.
Provides intelligent feature scoring and selection recommendations.

Features:
- Random Forest feature importance scoring
- Automatic model selection (classification vs regression)
- Preprocessing for ML models
- Feature ranking and selection recommendations
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Tuple, Optional, Any
import warnings

# Scikit-learn imports with fallback
try:
    from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor
    from sklearn.preprocessing import LabelEncoder
    from sklearn.model_selection import cross_val_score
    from sklearn.metrics import mean_squared_error, accuracy_score
    SKLEARN_AVAILABLE = True
except ImportError:
    SKLEARN_AVAILABLE = False

warnings.filterwarnings('ignore', category=UserWarning)


class FeatureAnalyzer:
    """
    Analyzes features and provides importance scoring using machine learning models.
    
    This class handles:
    - Automatic preprocessing for ML models
    - Target variable analysis
    - Feature importance scoring using Random Forest
    - Feature selection recommendations
    """
    
    def __init__(self):
        """Initialize the FeatureAnalyzer."""
        self.model = None
        self.feature_scores: Dict[str, float] = {}
        self.model_type: Optional[str] = None
        self.target_column: Optional[str] = None
        self.preprocessed_data: Optional[pd.DataFrame] = None
        self.label_encoders: Dict[str, Any] = {}
        
    def analyze_features(self, df: pd.DataFrame, target_column: str) -> Dict[str, Any]:
        """
        Analyze features and generate importance scores.
        
        Args:
            df: DataFrame to analyze
            target_column: Name of the target column
            
        Returns:
            Dictionary containing analysis results
        """
        if not SKLEARN_AVAILABLE:
            return {
                'error': 'Scikit-learn is not available. Please install it to use feature analysis.',
                'scores': {},
                'model_type': None,
                'model_performance': {}
            }
        
        try:
            self.target_column = target_column
            
            # Validate target column
            if target_column not in df.columns:
                return {
                    'error': f'Target column "{target_column}" not found in dataset.',
                    'scores': {},
                    'model_type': None,
                    'model_performance': {}
                }
            
            # Preprocess data for ML
            processed_df = self._preprocess_for_ml(df.copy())
            
            if processed_df is None or processed_df.empty:
                return {
                    'error': 'Data preprocessing failed. Dataset may have issues.',
                    'scores': {},
                    'model_type': None,
                    'model_performance': {}
                }
            
            # Separate features and target
            X = processed_df.drop(columns=[target_column])
            y = processed_df[target_column]
            
            # Determine if classification or regression
            self.model_type = self._determine_problem_type(y)
            
            # Train appropriate model
            model_performance = self._train_model(X, y)
            
            # Get feature importance scores
            self.feature_scores = self._calculate_feature_importance(X)
            
            return {
                'error': None,
                'scores': self.feature_scores,
                'model_type': self.model_type,
                'model_performance': model_performance,
                'feature_count': len(X.columns),
                'sample_count': len(X)
            }
            
        except Exception as e:
            return {
                'error': f'Feature analysis failed: {str(e)}',
                'scores': {},
                'model_type': None,
                'model_performance': {}
            }
    
    def _preprocess_for_ml(self, df: pd.DataFrame) -> Optional[pd.DataFrame]:
        """
        Preprocess DataFrame for machine learning.
        
        Args:
            df: Input DataFrame
            
        Returns:
            Preprocessed DataFrame ready for ML
        """
        try:
            # Reset label encoders for fresh start
            self.label_encoders = {}
            
            # Handle missing values
            for col in df.columns:
                if df[col].dtype in ['object', 'category']:
                    # Fill categorical missing values with mode or 'Unknown'
                    if df[col].isna().any():
                        mode_value = df[col].mode()
                        fill_value = mode_value[0] if len(mode_value) > 0 else 'Unknown'
                        df[col] = df[col].fillna(fill_value)
                else:
                    # Fill numeric missing values with median
                    if df[col].isna().any():
                        median_value = df[col].median()
                        if pd.isna(median_value):
                            # If median is NaN (all values are NaN), fill with 0
                            df[col] = df[col].fillna(0)
                        else:
                            df[col] = df[col].fillna(median_value)
            
            # Encode categorical variables
            for col in df.columns:
                if df[col].dtype in ['object', 'category']:
                    # Only encode if column has reasonable cardinality
                    unique_count = df[col].nunique()
                    if unique_count > 1 and unique_count < len(df) * 0.8:
                        le = LabelEncoder()
                        df[col] = le.fit_transform(df[col].astype(str))
                        self.label_encoders[col] = le
                    else:
                        # Drop columns with too many unique values or constant values
                        df = df.drop(columns=[col])
            
            # Remove columns with zero variance
            numeric_cols = df.select_dtypes(include=[np.number]).columns
            for col in numeric_cols:
                if df[col].var() == 0:
                    df = df.drop(columns=[col])
            
            # Ensure we have at least one feature column besides target
            if self.target_column in df.columns:
                feature_cols = [col for col in df.columns if col != self.target_column]
                if len(feature_cols) == 0:
                    return None
            
            return df
            
        except Exception as e:
            print(f"Preprocessing error: {e}")
            return None
    
    def _determine_problem_type(self, target_series: pd.Series) -> str:
        """
        Determine if the problem is classification or regression.
        
        Args:
            target_series: Target variable series
            
        Returns:
            'classification' or 'regression'
        """
        # Check if target is numeric
        if pd.api.types.is_numeric_dtype(target_series):
            unique_ratio = target_series.nunique() / len(target_series)
            unique_count = target_series.nunique()
            
            # Use classification if:
            # - Few unique values (< 20) OR
            # - Low unique ratio (< 10%) AND reasonable number of samples per class
            if unique_count < 20 or (unique_ratio < 0.1 and len(target_series) / unique_count > 10):
                return 'classification'
            else:
                return 'regression'
        else:
            # Non-numeric targets are classification
            return 'classification'
    
    def _train_model(self, X: pd.DataFrame, y: pd.Series) -> Dict[str, Any]:
        """
        Train the appropriate Random Forest model.
        
        Args:
            X: Feature matrix
            y: Target vector
            
        Returns:
            Dictionary with model performance metrics
        """
        try:
            if self.model_type == 'classification':
                self.model = RandomForestClassifier(
                    n_estimators=100,
                    random_state=42,
                    n_jobs=-1,
                    max_depth=10,
                    min_samples_split=5,
                    min_samples_leaf=2
                )
            else:
                self.model = RandomForestRegressor(
                    n_estimators=100,
                    random_state=42,
                    n_jobs=-1,
                    max_depth=10,
                    min_samples_split=5,
                    min_samples_leaf=2
                )
            
            # Train the model
            self.model.fit(X, y)
            
            # Calculate performance metrics using cross-validation
            performance = {}
            
            if len(X) > 100:  # Only do CV if we have enough samples
                try:
                    if self.model_type == 'classification':
                        cv_scores = cross_val_score(self.model, X, y, cv=3, scoring='accuracy')
                        performance = {
                            'cross_val_accuracy_mean': cv_scores.mean(),
                            'cross_val_accuracy_std': cv_scores.std(),
                            'score_type': 'accuracy'
                        }
                    else:
                        cv_scores = cross_val_score(self.model, X, y, cv=3, scoring='neg_mean_squared_error')
                        performance = {
                            'cross_val_mse_mean': -cv_scores.mean(),
                            'cross_val_mse_std': cv_scores.std(),
                            'score_type': 'mse'
                        }
                except:
                    # Fallback to simple train score if CV fails
                    train_score = self.model.score(X, y)
                    performance = {
                        'train_score': train_score,
                        'score_type': 'train_score'
                    }
            else:
                # For small datasets, just use train score
                train_score = self.model.score(X, y)
                performance = {
                    'train_score': train_score,
                    'score_type': 'train_score'
                }
            
            return performance
            
        except Exception as e:
            print(f"Model training error: {e}")
            return {'error': str(e)}
    
    def _calculate_feature_importance(self, X: pd.DataFrame) -> Dict[str, float]:
        """
        Calculate feature importance scores.
        
        Args:
            X: Feature matrix
            
        Returns:
            Dictionary mapping feature names to importance scores
        """
        if self.model is None:
            return {}
        
        try:
            # Get feature importances from the trained model
            importances = self.model.feature_importances_
            
            # Create dictionary mapping feature names to importance scores
            feature_importance_dict = {}
            for feature, importance in zip(X.columns, importances):
                feature_importance_dict[feature] = float(importance)
            
            return feature_importance_dict
            
        except Exception as e:
            print(f"Feature importance calculation error: {e}")
            return {}
    
    def get_top_features(self, n: int = 10) -> List[Tuple[str, float]]:
        """
        Get the top N most important features.
        
        Args:
            n: Number of top features to return
            
        Returns:
            List of tuples (feature_name, importance_score) sorted by importance
        """
        if not self.feature_scores:
            return []
        
        sorted_features = sorted(
            self.feature_scores.items(),
            key=lambda x: x[1],
            reverse=True
        )
        
        return sorted_features[:n]
    
    def get_feature_recommendations(self, threshold: float = 0.01) -> Dict[str, List[str]]:
        """
        Get feature selection recommendations based on importance scores.
        
        Args:
            threshold: Minimum importance threshold for keeping features
            
        Returns:
            Dictionary with 'keep' and 'remove' lists
        """
        if not self.feature_scores:
            return {'keep': [], 'remove': []}
        
        keep_features = []
        remove_features = []
        
        for feature, score in self.feature_scores.items():
            if score >= threshold:
                keep_features.append(feature)
            else:
                remove_features.append(feature)
        
        return {
            'keep': sorted(keep_features, key=lambda x: self.feature_scores[x], reverse=True),
            'remove': sorted(remove_features, key=lambda x: self.feature_scores[x], reverse=True)
        }
    
    def explain_feature_importance(self, feature_name: str) -> str:
        """
        Generate an explanation for a feature's importance score.
        
        Args:
            feature_name: Name of the feature to explain
            
        Returns:
            Human-readable explanation string
        """
        if feature_name not in self.feature_scores:
            return f"Feature '{feature_name}' not found in analysis."
        
        score = self.feature_scores[feature_name]
        
        # Get relative ranking
        sorted_features = sorted(self.feature_scores.items(), key=lambda x: x[1], reverse=True)
        rank = next((i for i, (name, _) in enumerate(sorted_features) if name == feature_name), -1) + 1
        
        # Generate explanation based on score and rank
        if score > 0.1:
            importance_level = "very high"
        elif score > 0.05:
            importance_level = "high"
        elif score > 0.02:
            importance_level = "moderate"
        elif score > 0.01:
            importance_level = "low"
        else:
            importance_level = "very low"
        
        explanation = (
            f"'{feature_name}' has a {importance_level} importance score of {score:.4f}. "
            f"It ranks #{rank} out of {len(self.feature_scores)} features for predicting the target variable."
        )
        
        if score < 0.01:
            explanation += " Consider removing this feature as it provides minimal predictive value."
        elif score > 0.1:
            explanation += " This is a key feature that strongly influences the target variable."
        
        return explanation
