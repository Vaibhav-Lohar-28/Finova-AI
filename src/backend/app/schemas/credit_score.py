"""
Credit Score & Segmentation Schemas
Pydantic models for API requests and responses
"""
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime


# ============================================================================
# Credit Score Schemas
# ============================================================================

class CreditFactorSchema(BaseModel):
    """Individual credit factor"""
    name: str
    weight: float
    score_contribution: float
    rating: str
    details: Optional[str] = None


class CalculateCreditScoreRequest(BaseModel):
    """Request to calculate credit score"""
    manual_features: Optional[Dict[str, Any]] = Field(
        None, 
        description="Optional manual feature overrides. If not provided, uses user's data."
    )


class CreditScoreResponse(BaseModel):
    """Credit score calculation response"""
    id: Optional[int] = None
    score: int = Field(..., ge=300, le=850)
    range: str  # excellent, good, fair, poor, very_poor
    rating: str  # Excellent, Good, Fair, Poor, Very Poor
    
    # Risk
    default_probability: Optional[float] = None
    risk_category: Optional[str] = None  # low, medium, high
    
    # Details
    factors: Optional[List[Dict[str, Any]]] = None
    recommendations: Optional[List[str]] = None
    improvement_tips: Optional[List[str]] = None
    
    # Timestamps
    calculated_at: Optional[datetime] = None
    expires_at: Optional[datetime] = None
    is_expired: Optional[bool] = False
    
    class Config:
        from_attributes = True


class CreditScoreHistoryResponse(BaseModel):
    """Credit score history entry"""
    id: int
    score: int
    range: str
    rating: str
    risk_category: Optional[str] = None
    calculated_at: datetime
    
    class Config:
        from_attributes = True


class ImprovementTipsResponse(BaseModel):
    """Credit improvement tips response"""
    current_score: Optional[int] = None
    target_score: int
    tips: List[str]
    potential_improvement: str


# ============================================================================
# Segmentation Schemas
# ============================================================================

class CustomerSegmentResponse(BaseModel):
    """Customer segmentation response"""
    segment: str  # vip, premium, standard, growing, high_risk, at_risk
    segment_name: str
    description: str
    
    # Analysis
    cluster_confidence: Optional[float] = None
    lifetime_value_estimate: Optional[float] = None
    churn_risk: Optional[str] = None  # low, medium, high
    
    # Business rules
    recommended_products: List[str]
    interest_rate_range: tuple[float, float]
    max_loan_multiplier: float
    marketing_strategy: str
    
    segmented_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True


class SegmentAnalyticsResponse(BaseModel):
    """Segment analytics response"""
    total_segmented: int
    segment_distribution: Dict[str, int]
    average_credit_scores: Dict[str, float]
    generated_at: datetime


# ============================================================================
# Bulk Operations Schemas
# ============================================================================

class BulkSegmentRequest(BaseModel):
    """Request to segment multiple users"""
    user_ids: Optional[List[int]] = Field(None, description="Specific user IDs to segment. If None, segments all users.")


class BulkSegmentResponse(BaseModel):
    """Bulk segmentation response"""
    processed: int
    segments: Dict[str, int]
    errors: List[str]


class SegmentComparisonItem(BaseModel):
    """Item for segment comparison"""
    metric: str
    user_value: float
    segment_avg: float
    percentile: int  # 0-100


class SegmentComparisonResponse(BaseModel):
    """Comparison of user to their segment"""
    segment: str
    comparisons: List[SegmentComparisonItem]
    insights: List[str]
