"""
Credit Score Model
Database model for storing credit score history and details
"""
from sqlalchemy import Column, Integer, String, DateTime, Numeric, Text, ForeignKey, JSON
from sqlalchemy.orm import relationship
from datetime import datetime
from app.database import Base


class CreditScore(Base):
    """
    Credit Score History Model
    
    Stores detailed credit score calculations with factor breakdowns
    """
    __tablename__ = "credit_scores"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    
    # Score details
    score = Column(Integer, nullable=False)  # 300-850
    range_category = Column(String(20))  # excellent, good, fair, poor, very_poor
    rating = Column(String(20))  # Excellent, Good, Fair, Poor, Very Poor
    
    # Risk assessment
    default_probability = Column(Numeric(5, 4))  # 0.0000 to 1.0000
    risk_category = Column(String(20))  # low, medium, high
    
    # Factor breakdown (JSON)
    payment_history_score = Column(Numeric(5, 2))
    payment_history_weight = Column(Integer, default=35)
    payment_history_rating = Column(String(20))
    
    credit_utilization_score = Column(Numeric(5, 2))
    credit_utilization_weight = Column(Integer, default=30)
    credit_utilization_rating = Column(String(20))
    
    credit_history_score = Column(Numeric(5, 2))
    credit_history_weight = Column(Integer, default=15)
    credit_history_rating = Column(String(20))
    
    credit_mix_score = Column(Numeric(5, 2))
    credit_mix_weight = Column(Integer, default=10)
    credit_mix_rating = Column(String(20))
    
    new_credit_score = Column(Numeric(5, 2))
    new_credit_weight = Column(Integer, default=10)
    new_credit_rating = Column(String(20))
    
    # Full factor details as JSON
    factors_detail = Column(JSON)
    
    # Recommendations
    recommendations = Column(JSON)  # List of recommendations
    improvement_tips = Column(JSON)  # List of improvement tips
    
    # Input features snapshot (for reproducibility)
    input_features = Column(JSON)
    
    # Model metadata
    model_version = Column(String(20), default="1.0.0")
    
    # Timestamps
    calculated_at = Column(DateTime, default=datetime.utcnow)
    expires_at = Column(DateTime)  # Score validity (e.g., 30 days)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    user = relationship("User", back_populates="credit_scores")
    
    def __repr__(self):
        return f"<CreditScore(id={self.id}, user_id={self.user_id}, score={self.score})>"
    
    def to_dict(self):
        """Convert to dictionary"""
        return {
            "id": self.id,
            "user_id": self.user_id,
            "score": self.score,
            "range": self.range_category,
            "rating": self.rating,
            "default_probability": float(self.default_probability) if self.default_probability else None,
            "risk_category": self.risk_category,
            "factors": {
                "payment_history": {
                    "score": float(self.payment_history_score) if self.payment_history_score else None,
                    "weight": self.payment_history_weight,
                    "rating": self.payment_history_rating
                },
                "credit_utilization": {
                    "score": float(self.credit_utilization_score) if self.credit_utilization_score else None,
                    "weight": self.credit_utilization_weight,
                    "rating": self.credit_utilization_rating
                },
                "credit_history": {
                    "score": float(self.credit_history_score) if self.credit_history_score else None,
                    "weight": self.credit_history_weight,
                    "rating": self.credit_history_rating
                },
                "credit_mix": {
                    "score": float(self.credit_mix_score) if self.credit_mix_score else None,
                    "weight": self.credit_mix_weight,
                    "rating": self.credit_mix_rating
                },
                "new_credit": {
                    "score": float(self.new_credit_score) if self.new_credit_score else None,
                    "weight": self.new_credit_weight,
                    "rating": self.new_credit_rating
                }
            },
            "recommendations": self.recommendations,
            "improvement_tips": self.improvement_tips,
            "calculated_at": self.calculated_at.isoformat() if self.calculated_at else None,
            "model_version": self.model_version
        }


class UserSegment(Base):
    """
    User Segmentation Model
    Stores customer segment assignment and details
    """
    __tablename__ = "user_segments"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    
    # Segment details
    segment = Column(String(50), nullable=False)  # vip, premium, standard, growing, high_risk, at_risk
    segment_name = Column(String(100))
    
    # Cluster info (if ML-based)
    cluster_id = Column(Integer, default=-1)
    cluster_confidence = Column(Numeric(3, 3))  # 0.000 to 1.000
    
    # Features used for segmentation
    features_snapshot = Column(JSON)
    
    # Comparison to segment average
    vs_segment_avg = Column(JSON)
    
    # Business metrics
    lifetime_value_estimate = Column(Numeric(12, 2))
    churn_risk = Column(String(20))  # low, medium, high
    
    # Model metadata
    model_version = Column(String(20), default="1.0.0")
    
    # Timestamps
    segmented_at = Column(DateTime, default=datetime.utcnow)
    resegmented_at = Column(DateTime)  # When last updated
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    user = relationship("User", back_populates="segments")
    
    def __repr__(self):
        return f"<UserSegment(id={self.id}, user_id={self.user_id}, segment={self.segment})>"
    
    def to_dict(self):
        """Convert to dictionary"""
        return {
            "id": self.id,
            "user_id": self.user_id,
            "segment": self.segment,
            "segment_name": self.segment_name,
            "cluster_id": self.cluster_id,
            "cluster_confidence": float(self.cluster_confidence) if self.cluster_confidence else None,
            "lifetime_value_estimate": float(self.lifetime_value_estimate) if self.lifetime_value_estimate else None,
            "churn_risk": self.churn_risk,
            "segmented_at": self.segmented_at.isoformat() if self.segmented_at else None,
            "model_version": self.model_version
        }


class CreditScoreHistory(Base):
    """
    Monthly credit score tracking
    For trend analysis and reporting
    """
    __tablename__ = "credit_score_history"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    
    # Monthly snapshot
    year = Column(Integer, nullable=False)
    month = Column(Integer, nullable=False)
    
    score = Column(Integer, nullable=False)
    score_change = Column(Integer, default=0)  # Change from previous month
    
    # Factor changes
    factor_changes = Column(JSON)
    
    # Events that affected score
    events = Column(JSON)  # List of events (payments, new accounts, etc.)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f"<CreditScoreHistory(user_id={self.user_id}, {self.year}-{self.month}: {self.score})>"
