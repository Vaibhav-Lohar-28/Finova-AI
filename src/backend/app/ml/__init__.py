"""
Finova ML Module

Contains machine learning models and utilities for:
- Loan default prediction
- Customer segmentation
- Credit scoring
- Data pipeline processing
"""

import logging

logger = logging.getLogger(__name__)

# Default Prediction (always available)
from app.ml.default_predictor import DefaultPredictor, get_predictor, predict_default

# Data Pipeline (always available)
from app.ml.data_pipeline import DataPipeline, get_training_data

# Optional imports - may not be available during development
_try_imports = {}

# Customer Segmentation
try:
    from app.ml.customer_segmentation import (
        CustomerSegmentation,
        get_segmentation_model,
        predict_customer_segment,
        batch_predict_segments,
        SegmentProfile
    )
    _try_imports['customer_segmentation'] = True
except ImportError as e:
    logger.debug(f"Customer segmentation module not available: {e}")
    _try_imports['customer_segmentation'] = False
    CustomerSegmentation = None
    get_segmentation_model = None
    predict_customer_segment = None
    batch_predict_segments = None
    SegmentProfile = None

# Credit Scoring
try:
    from app.ml.credit_scoring import (
        CreditScorer,
        CreditScoreResult,
        get_credit_scorer,
        calculate_credit_score,
        batch_calculate_credit_scores,
        SCORE_CATEGORIES,
        DEFAULT_WEIGHTS,
    )
    _try_imports['credit_scoring'] = True
except ImportError as e:
    logger.debug(f"Credit scoring module not available: {e}")
    _try_imports['credit_scoring'] = False
    CreditScorer = None
    CreditScoreResult = None
    get_credit_scorer = None
    calculate_credit_score = None
    batch_calculate_credit_scores = None
    SCORE_CATEGORIES = None
    DEFAULT_WEIGHTS = None


__all__ = [
    # Default Prediction
    'DefaultPredictor',
    'get_predictor',
    'predict_default',
    
    # Customer Segmentation
    'CustomerSegmentation',
    'get_segmentation_model',
    'predict_customer_segment',
    'batch_predict_segments',
    'SegmentProfile',
    
    # Credit Scoring
    'CreditScorer',
    'CreditScoreResult',
    'get_credit_scorer',
    'calculate_credit_score',
    'batch_calculate_credit_scores',
    'SCORE_CATEGORIES',
    'DEFAULT_WEIGHTS',
    
    # Data Pipeline
    'DataPipeline',
    'get_training_data',
]


def get_ml_status() -> dict:
    """Get status of ML modules availability"""
    return {
        'default_predictor': True,
        'data_pipeline': True,
        'customer_segmentation': _try_imports.get('customer_segmentation', False),
        'credit_scoring': _try_imports.get('credit_scoring', False),
    }
