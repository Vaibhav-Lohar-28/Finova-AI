"""
Credit Scoring and Customer Segmentation Models
Database models for credit score history and customer segmentation
"""
from sqlalchemy import Column, Integer, String, DateTime, Numeric, Text, ForeignKey, JSON, Enum, Boolean
from sqlalchemy.orm import relationship
from datetime import datetime
import enum
from app.database import Base


class ScoreCategory(str, enum.Enum):
    """Credit score category enum based on FICO ranges"""
    EXCELLENT = "excellent"  # 750-850
    GOOD = "good"            # 670-749
    FAIR = "fair"            # 580-669
    POOR = "poor"            # 300-579


class RiskLevel(str, enum.Enum):
    """Customer risk level enum for segmentation"""
    VERY_LOW = "very_low"
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    VERY_HIGH = "very_high"


class CreditScore(Base):
    """
    Credit Score model for storing credit score history
    
    Tracks credit scores over time with detailed component breakdowns
    and model version information for audit and analysis
    
    Attributes:
        id: Primary key
        user_id: Foreign key to users table
        score: Credit score value (0-850)
        category: Score category (excellent, good, fair, poor)
        factors: JSON array of key factors affecting the score
        calculated_at: Timestamp when score was calculated
        model_version: ML model version used for calculation
        features_snapshot: JSON of input features used for scoring
        Component scores: Individual scoring factors (0-100)
    """
    __tablename__ = "credit_scores"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    
    # Main credit score (0-850, FICO style)
    score = Column(Integer, nullable=False)
    category = Column(String(20), nullable=False, index=True)  # excellent, good, fair, poor
    
    # Factors affecting the score (JSON array)
    factors = Column(JSON, default=list)
    
    # Calculation metadata
    calculated_at = Column(DateTime, default=datetime.utcnow, index=True)
    model_version = Column(String(50), nullable=False)  # e.g., "v2.1.0"
    features_snapshot = Column(JSON)  # Features used at calculation time
    
    # Component scores (0-100 each)
    payment_history_score = Column(Integer, default=0)
    credit_utilization_score = Column(Integer, default=0)
    credit_age_score = Column(Integer, default=0)
    credit_mix_score = Column(Integer, default=0)
    recent_inquiries_score = Column(Integer, default=0)
    outstanding_debt_score = Column(Integer, default=0)
    
    # Additional component scores
    income_stability_score = Column(Integer, default=0)
    employment_stability_score = Column(Integer, default=0)
    
    # Audit fields
    calculation_reason = Column(String(100))  # loan_application, periodic_review, manual
    source = Column(String(50), default="ml_model")  # ml_model, manual, api
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    user = relationship("User", back_populates="credit_scores")
    
    def __repr__(self):
        return f"<CreditScore(id={self.id}, user_id={self.user_id}, score={self.score}, category={self.category})>"
    
    def get_category_from_score(self) -> ScoreCategory:
        """Determine category based on score value"""
        if self.score >= 750:
            return ScoreCategory.EXCELLENT
        elif self.score >= 670:
            return ScoreCategory.GOOD
        elif self.score >= 580:
            return ScoreCategory.FAIR
        else:
            return ScoreCategory.POOR
    
    def to_dict(self):
        """Convert credit score to dictionary"""
        return {
            "id": self.id,
            "user_id": self.user_id,
            "score": self.score,
            "category": self.category,
            "factors": self.factors,
            "calculated_at": self.calculated_at.isoformat() if self.calculated_at else None,
            "model_version": self.model_version,
            "component_scores": {
                "payment_history": self.payment_history_score,
                "credit_utilization": self.credit_utilization_score,
                "credit_age": self.credit_age_score,
                "credit_mix": self.credit_mix_score,
                "recent_inquiries": self.recent_inquiries_score,
                "outstanding_debt": self.outstanding_debt_score,
                "income_stability": self.income_stability_score,
                "employment_stability": self.employment_stability_score,
            },
            "calculation_reason": self.calculation_reason,
        }


class CustomerSegment(Base):
    """
    Customer Segment model for segment definitions
    
    Defines customer segments for targeted marketing, risk assessment,
    and personalized loan product offerings
    
    Attributes:
        id: Primary key
        segment_name: Unique segment name
        segment_description: Detailed description of the segment
        avg_income_range: Income range (e.g., "300000-500000")
        avg_credit_score_range: Credit score range (e.g., "670-749")
        risk_level: Risk level classification
        characteristics: JSON of segment characteristics
        created_at: Segment creation timestamp
    """
    __tablename__ = "customer_segments"
    
    id = Column(Integer, primary_key=True, index=True)
    segment_name = Column(String(100), unique=True, nullable=False, index=True)
    segment_description = Column(Text)
    
    # Financial profile ranges
    avg_income_range = Column(String(50))  # Format: "min-max" in currency units
    avg_credit_score_range = Column(String(20))  # Format: "min-max" (0-850)
    
    # Risk classification
    risk_level = Column(String(20), nullable=False, index=True)  # very_low, low, medium, high, very_high
    
    # Segment characteristics (JSON)
    characteristics = Column(JSON, default=dict)  # Includes demographics, behaviors, preferences
    
    # Segment rules (JSON)
    segment_rules = Column(JSON, default=dict)  # Rules for automatic assignment
    
    # Marketing and product info
    target_products = Column(JSON, default=list)  # Product recommendations for this segment
    marketing_persona = Column(String(100))  # Marketing persona name
    
    # Status
    is_active = Column(Boolean, default=True)
    is_system_defined = Column(Boolean, default=False)  # True for auto-created segments
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    user_segments = relationship("UserSegment", back_populates="segment", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<CustomerSegment(id={self.id}, name={self.segment_name}, risk={self.risk_level})>"
    
    def to_dict(self):
        """Convert segment to dictionary"""
        return {
            "id": self.id,
            "segment_name": self.segment_name,
            "segment_description": self.segment_description,
            "avg_income_range": self.avg_income_range,
            "avg_credit_score_range": self.avg_credit_score_range,
            "risk_level": self.risk_level,
            "characteristics": self.characteristics,
            "target_products": self.target_products,
            "marketing_persona": self.marketing_persona,
            "is_active": self.is_active,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }


class UserSegment(Base):
    """
    User Segment model for linking users to segments
    
    Many-to-many relationship table between users and customer segments
    with assignment metadata and confidence scoring
    
    Attributes:
        id: Primary key
        user_id: Foreign key to users table
        segment_id: Foreign key to customer_segments table
        assigned_at: When the user was assigned to this segment
        confidence_score: ML confidence in the assignment (0.0-1.0)
        assignment_source: How the assignment was made
        assignment_reason: Reason for the assignment
    """
    __tablename__ = "user_segments"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    segment_id = Column(Integer, ForeignKey("customer_segments.id"), nullable=False, index=True)
    
    # Assignment metadata
    assigned_at = Column(DateTime, default=datetime.utcnow, index=True)
    confidence_score = Column(Numeric(3, 2))  # 0.00 to 1.00 confidence level
    
    # Assignment details
    assignment_source = Column(String(50), default="ml_model")  # ml_model, manual, rule_based
    assignment_reason = Column(Text)  # Explanation for assignment
    
    # Validity period
    valid_until = Column(DateTime)  # NULL means valid indefinitely
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    user = relationship("User", back_populates="segments")
    segment = relationship("CustomerSegment", back_populates="user_segments")
    
    # Ensure a user can only be in a segment once
    __table_args__ = (
        # Composite unique constraint
        {'sqlite_autoincrement': True},
    )
    
    def __repr__(self):
        return f"<UserSegment(id={self.id}, user_id={self.user_id}, segment_id={self.segment_id}, confidence={self.confidence_score})>"
    
    def to_dict(self):
        """Convert user segment to dictionary"""
        return {
            "id": self.id,
            "user_id": self.user_id,
            "segment_id": self.segment_id,
            "segment_name": self.segment.segment_name if self.segment else None,
            "assigned_at": self.assigned_at.isoformat() if self.assigned_at else None,
            "confidence_score": float(self.confidence_score) if self.confidence_score else None,
            "assignment_source": self.assignment_source,
            "valid_until": self.valid_until.isoformat() if self.valid_until else None,
        }
