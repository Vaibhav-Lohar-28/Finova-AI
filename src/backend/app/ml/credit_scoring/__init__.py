"""
Credit Scoring & Customer Segmentation Module

This module provides:
- Credit Score calculation (0-850 scale similar to CIBIL)
- Customer segmentation using clustering algorithms
- Creditworthiness assessment
"""

from .credit_scorer import CreditScorer, get_credit_scorer
from .customer_segmentation import CustomerSegmentation, get_segmentation
from .models import (
    CreditScoreResult, CustomerSegment, CreditFactor,
    CreditScoreRequest, SegmentationFeatures, CustomerSegmentationResult,
    CreditScoreRange, SegmentProfile
)

__all__ = [
    'CreditScorer',
    'get_credit_scorer',
    'CustomerSegmentation',
    'get_segmentation',
    'CreditScoreResult',
    'CustomerSegment',
    'CreditFactor',
    'CreditScoreRequest',
    'SegmentationFeatures',
    'CustomerSegmentationResult',
    'CreditScoreRange',
    'SegmentProfile'
]
