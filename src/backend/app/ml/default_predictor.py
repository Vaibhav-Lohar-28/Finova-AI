"""
Default Prediction Model
Load trained model and make predictions
"""
import pickle
import json
import numpy as np
import pandas as pd
from pathlib import Path
from typing import Dict, Any, List, Optional
import logging

from app.config import settings

logger = logging.getLogger(__name__)


class DefaultPredictor:
    """
    Loan Default Prediction Model
    
    Loads trained XGBoost model and provides prediction interface
    """
    
    def __init__(self):
        self.model = None
        self.scaler = None
        self.feature_names = []
        self.metadata = {}
        self.model_loaded = False
        self._load_model()
    
    def _load_model(self) -> None:
        """Load model, scaler, and metadata from disk"""
        try:
            model_dir = Path(settings.MODEL_PATH)
            
            # Load model
            model_path = model_dir / 'default_predictor.pkl'
            if model_path.exists():
                with open(model_path, 'rb') as f:
                    self.model = pickle.load(f)
                logger.info(f"Model loaded from {model_path}")
            else:
                logger.warning(f"Model file not found: {model_path}")
                return
            
            # Load scaler
            scaler_path = model_dir / 'scaler.pkl'
            if scaler_path.exists():
                with open(scaler_path, 'rb') as f:
                    self.scaler = pickle.load(f)
                logger.info(f"Scaler loaded from {scaler_path}")
            
            # Load feature names
            features_path = model_dir / 'features.txt'
            if features_path.exists():
                with open(features_path, 'r') as f:
                    self.feature_names = [line.strip() for line in f.readlines()]
                logger.info(f"Loaded {len(self.feature_names)} feature names")
            
            # Load metadata
            metadata_path = model_dir / 'default_predictor_metadata.json'
            if metadata_path.exists():
                with open(metadata_path, 'r') as f:
                    self.metadata = json.load(f)
                logger.info(f"Metadata loaded from {metadata_path}")
            
            self.model_loaded = True
            logger.info("DefaultPredictor initialized successfully")
            
        except Exception as e:
            logger.error(f"Error loading model: {e}")
            self.model_loaded = False
    
    def predict(self, features: Dict[str, Any]) -> Dict[str, Any]:
        """
        Make default prediction for a single loan application
        
        Args:
            features: Dictionary with feature values
            
        Returns:
            Dictionary with prediction results
        """
        if not self.model_loaded:
            return {
                'error': 'Model not loaded',
                'default_probability': 0.5,
                'will_default': False,
                'risk_category': 'unknown',
                'confidence': 0.0
            }
        
        try:
            # Create feature vector
            feature_vector = []
            missing_features = []
            
            for feature in self.feature_names:
                if feature in features:
                    value = features[feature]
                    # Handle None/null values
                    if value is None:
                        value = 0.0
                    feature_vector.append(float(value))
                else:
                    missing_features.append(feature)
                    feature_vector.append(0.0)  # Default value
            
            if missing_features:
                logger.warning(f"Missing features: {missing_features}")
            
            # Convert to numpy array and reshape
            X = np.array(feature_vector).reshape(1, -1)
            
            # Scale features
            if self.scaler:
                X = self.scaler.transform(X)
            
            # Predict
            probability = float(self.model.predict_proba(X)[0][1])
            prediction = bool(self.model.predict(X)[0])
            
            # Determine risk category
            if probability < 0.1:
                risk_category = 'low'
            elif probability < 0.3:
                risk_category = 'medium'
            else:
                risk_category = 'high'
            
            # Calculate confidence (distance from 0.5)
            confidence = abs(probability - 0.5) * 2
            
            return {
                'default_probability': probability,
                'will_default': prediction,
                'risk_category': risk_category,
                'confidence': confidence,
                'missing_features': missing_features if missing_features else None
            }
            
        except Exception as e:
            logger.error(f"Prediction error: {e}")
            return {
                'error': str(e),
                'default_probability': 0.5,
                'will_default': False,
                'risk_category': 'unknown',
                'confidence': 0.0
            }
    
    def predict_batch(self, features_list: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Make predictions for multiple loan applications
        
        Args:
            features_list: List of feature dictionaries
            
        Returns:
            List of prediction results
        """
        return [self.predict(features) for features in features_list]
    
    def get_model_info(self) -> Dict[str, Any]:
        """Get model information and metrics"""
        if not self.model_loaded:
            return {'status': 'not_loaded'}
        
        return {
            'status': 'loaded',
            'model_type': self.metadata.get('model_type', 'XGBoost'),
            'version': self.metadata.get('version', '1.0.0'),
            'created_at': self.metadata.get('created_at'),
            'training_samples': self.metadata.get('training_samples'),
            'features': self.feature_names,
            'metrics': self.metadata.get('metrics', {})
        }
    
    def get_feature_importance(self) -> Dict[str, float]:
        """Get feature importance from model"""
        if not self.model_loaded or self.model is None:
            return {}
        
        importances = self.model.feature_importances_
        return dict(zip(self.feature_names, importances))


# Singleton instance
_predictor = None


def get_predictor() -> DefaultPredictor:
    """Get or create singleton predictor instance"""
    global _predictor
    if _predictor is None:
        _predictor = DefaultPredictor()
    return _predictor


# Convenience function
def predict_default(features: Dict[str, Any]) -> Dict[str, Any]:
    """
    Quick function to make a default prediction
    
    Usage:
        result = predict_default({
            'loan_amnt': 10000,
            'int_rate': 13.5,
            'fico_avg': 700,
            ...
        })
    """
    predictor = get_predictor()
    return predictor.predict(features)
