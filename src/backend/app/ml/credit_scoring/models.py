"""
Credit Scoring Data Models
Pydantic models for credit score and segmentation data
"""
from pydantic import BaseModel, Field
from typing import Dict, Any, List, Optional
from datetime import datetime
from enum import Enum


class CreditScoreRange(str, Enum):
    """Credit score ranges"""
    EXCELLENT = "excellent"      # 750-850
    GOOD = "good"                # 700-749
    FAIR = "fair"                # 650-699
    POOR = "poor"                # 550-649
    VERY_POOR = "very_poor"      # 300-549


class CreditFactor(BaseModel):
    """Individual credit factor contributing to score"""
    name: str
    weight: float = Field(..., ge=0, le=100, description="Weight percentage")
    score_contribution: float = Field(..., description="Points contributed")
    rating: str = Field(..., description="excellent/good/fair/poor")
    details: Optional[str] = None


class CreditScoreResult(BaseModel):
    """Complete credit score result"""
    score: int = Field(..., ge=300, le=850, description="Credit score (300-850)")
    range: CreditScoreRange
    rating: str = Field(..., description="Overall rating")
    
    # Score breakdown
    factors: List[CreditFactor]
    
    # Risk assessment
    default_probability: float = Field(..., ge=0, le=1)
    risk_category: str = Field(..., description="low/medium/high")
    
    # Recommendations
    recommendations: List[str]
    improvement_tips: List[str]
    
    # Metadata
    calculated_at: datetime
    model_version: str
    
    class Config:
        json_schema_extra = {
            "example": {
                "score": 742,
                "range": "good",
                "rating": "Good",
                "factors": [
                    {
                        "name": "Payment History",
                        "weight": 35,
                        "score_contribution": 260,
                        "rating": "excellent",
                        "details": "98% on-time payments"
                    }
                ],
                "default_probability": 0.12,
                "risk_category": "low",
                "recommendations": ["Eligible for premium rates"],
                "improvement_tips": ["Maintain payment consistency"],
                "calculated_at": "2024-01-15T10:30:00Z",
                "model_version": "1.0.0"
            }
        }


class CustomerSegment(str, Enum):
    """Customer segmentation categories"""
    PREMIUM = "premium"              # High value, low risk
    STANDARD = "standard"            # Average value, average risk
    GROWING = "growing"              # Potential to grow
    HIGH_RISK = "high_risk"          # High risk, needs monitoring
    NEW_CUSTOMER = "new_customer"    # Limited history
    VIP = "vip"                      # Very high value
    AT_RISK = "at_risk"              # Showing signs of financial stress


class SegmentProfile(BaseModel):
    """Profile of a customer segment"""
    segment: CustomerSegment
    name: str
    description: str
    
    # Characteristics
    avg_credit_score: int
    avg_income: float
    avg_loan_amount: float
    default_rate: float
    
    # Business rules
    max_loan_multiplier: float = Field(..., description="Max loan = income * multiplier")
    interest_rate_range: tuple[float, float]
    
    # Marketing
    recommended_products: List[str]
    marketing_strategy: str


class CustomerSegmentationResult(BaseModel):
    """Customer segmentation result"""
    customer_id: str
    segment: CustomerSegment
    segment_name: str
    
    # Cluster info
    cluster_id: int
    cluster_confidence: float
    
    # Comparison to segment
    vs_segment_avg: Dict[str, Any]
    
    # Business insights
    lifetime_value_estimate: float
    churn_risk: str
    
    # Timestamp
    segmented_at: datetime


class CreditScoreRequest(BaseModel):
    """Request to calculate credit score"""
    # Personal info
    annual_income: float = Field(..., gt=0)
    employment_length: int = Field(default=0, ge=0)
    
    # Credit history
    fico_score: Optional[int] = Field(default=None, ge=300, le=850)
    total_accounts: int = Field(default=0, ge=0)
    open_accounts: int = Field(default=0, ge=0)
    
    # Payment history
    on_time_payments: int = Field(default=0, ge=0)
    late_payments_30d: int = Field(default=0, ge=0)
    late_payments_60d: int = Field(default=0, ge=0)
    late_payments_90d: int = Field(default=0, ge=0)
    
    # Credit utilization
    revolving_balance: float = Field(default=0, ge=0)
    revolving_limit: float = Field(default=1, ge=0)
    
    # Loan history
    total_loan_amount: float = Field(default=0, ge=0)
    active_loans: int = Field(default=0, ge=0)
    
    # Derogatory marks
    delinquencies_2yrs: int = Field(default=0, ge=0)
    bankruptcies: int = Field(default=0, ge=0)
    public_records: int = Field(default=0, ge=0)
    inquiries_last_6m: int = Field(default=0, ge=0)
    
    # Property
    home_ownership: str = Field(default="RENT", pattern="^(RENT|MORTGAGE|OWN)$")
    mortgage_accounts: int = Field(default=0, ge=0)
    
    # Existing relationship
    existing_customer: bool = Field(default=False)
    previous_loans_paid: int = Field(default=0, ge=0)


class SegmentationFeatures(BaseModel):
    """Features for customer segmentation"""
    credit_score: int
    annual_income: float
    total_loan_amount: float
    active_loans: int
    payment_consistency: float  # 0-1
    credit_utilization: float   # 0-1
    account_age_months: int
    transaction_frequency: int
    avg_transaction_amount: float
    digital_engagement_score: float  # 0-1
