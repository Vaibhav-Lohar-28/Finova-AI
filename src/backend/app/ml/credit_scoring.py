"""
Credit Scoring Model for Finova Loan Management System

This module implements a comprehensive credit scoring system that calculates
credit scores on a 0-850 scale (similar to CIBIL/FICO). It considers multiple
factors including payment history, credit utilization, credit history length,
credit mix, new credit inquiries, debt-to-income ratio, and employment stability.

Author: Finova AI Team
Version: 1.0.0
"""

import json
import logging
import pickle
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple, Union

import numpy as np
import pandas as pd
from sklearn.ensemble import GradientBoostingRegressor, RandomForestRegressor
from sklearn.linear_model import LinearRegression
from sklearn.preprocessing import MinMaxScaler, StandardScaler

from app.config import settings

logger = logging.getLogger(__name__)


# Score category definitions (aligned with CIBIL/FICO standards)
SCORE_CATEGORIES = {
    "Excellent": {"min": 750, "max": 850, "color": "#28a745", "risk": "Very Low"},
    "Very Good": {"min": 700, "max": 749, "color": "#6f42c1", "risk": "Low"},
    "Good": {"min": 650, "max": 699, "color": "#17a2b8", "risk": "Moderate"},
    "Fair": {"min": 600, "max": 649, "color": "#fd7e14", "risk": "High"},
    "Poor": {"min": 300, "max": 599, "color": "#dc3545", "risk": "Very High"},
    "No Score": {"min": 0, "max": 299, "color": "#6c757d", "risk": "Unknown"},
}

# Weight factors for credit score calculation (standard industry weights)
DEFAULT_WEIGHTS = {
    "payment_history": 0.35,      # 35% - Most important factor
    "credit_utilization": 0.30,   # 30% - Second most important
    "credit_history_length": 0.15, # 15% - Length of credit history
    "credit_mix": 0.10,           # 10% - Types of credit
    "new_credit": 0.10,           # 10% - Recent inquiries
}

# Feature names for ML model
FEATURE_NAMES = [
    "payment_history_score",
    "credit_utilization_ratio",
    "credit_history_months",
    "num_credit_accounts",
    "num_active_accounts",
    "num_loan_types",
    "recent_inquiries_6m",
    "recent_inquiries_12m",
    "debt_to_income_ratio",
    "total_credit_limit",
    "total_credit_used",
    "avg_account_age_months",
    "num_delinquencies_30d",
    "num_delinquencies_60d",
    "num_delinquencies_90d",
    "worst_delinquency_status",
    "employment_years",
    "monthly_income",
    "monthly_debt_payments",
    "num_accounts_opened_12m",
]


class CreditScoreResult:
    """
    Result class for credit score calculation containing detailed information
    """
    
    def __init__(
        self,
        score: int,
        category: str,
        factors: Dict[str, Any],
        recommendations: List[str],
        risk_level: str,
        timestamp: datetime = None
    ):
        self.score = score
        self.category = category
        self.factors = factors
        self.recommendations = recommendations
        self.risk_level = risk_level
        self.timestamp = timestamp or datetime.utcnow()
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert result to dictionary"""
        return {
            "score": self.score,
            "category": self.category,
            "risk_level": self.risk_level,
            "factors": self.factors,
            "recommendations": self.recommendations,
            "timestamp": self.timestamp.isoformat() if self.timestamp else None,
        }
    
    def __repr__(self) -> str:
        return f"<CreditScoreResult(score={self.score}, category={self.category})>"


class CreditScorer:
    """
    Credit Scoring Model for Finova Loan Management System
    
    Calculates credit scores on a 0-850 scale using multiple factors including:
    - Payment history (35%)
    - Credit utilization (30%)
    - Credit history length (15%)
    - Credit mix (10%)
    - New credit inquiries (10%)
    - Additional: Debt-to-income ratio, employment stability
    
    Supports both rule-based and ML-based scoring methods.
    """
    
    def __init__(
        self,
        model_path: Optional[str] = None,
        use_ml_model: bool = False,
        weights: Optional[Dict[str, float]] = None
    ):
        """
        Initialize the CreditScorer with optional pre-trained model
        
        Args:
            model_path: Path to pre-trained model directory
            use_ml_model: Whether to use ML model for scoring (vs rule-based)
            weights: Custom weights for scoring factors
        """
        self.model_path = Path(model_path or settings.MODEL_PATH) / "credit_scoring"
        self.use_ml_model = use_ml_model
        self.weights = weights or DEFAULT_WEIGHTS.copy()
        
        # ML model components
        self.model = None
        self.scaler = None
        self.feature_names = FEATURE_NAMES.copy()
        self.model_loaded = False
        self.model_metadata = {}
        
        # Initialize weights validation
        self._validate_weights()
        
        # Load pre-trained model if available and requested
        if use_ml_model:
            self._load_model()
        
        logger.info(f"CreditScorer initialized (ML: {use_ml_model})")
    
    def _validate_weights(self) -> None:
        """Validate that weights sum to approximately 1.0"""
        total_weight = sum(self.weights.values())
        if not 0.99 <= total_weight <= 1.01:
            logger.warning(f"Weights sum to {total_weight:.2f}, normalizing to 1.0")
            # Normalize weights
            for key in self.weights:
                self.weights[key] /= total_weight
    
    def _load_model(self) -> None:
        """Load pre-trained ML model and scaler from disk"""
        try:
            self.model_path.mkdir(parents=True, exist_ok=True)
            
            # Load ML model
            model_file = self.model_path / "credit_score_model.pkl"
            if model_file.exists():
                with open(model_file, 'rb') as f:
                    self.model = pickle.load(f)
                logger.info(f"ML model loaded from {model_file}")
            else:
                logger.warning(f"ML model not found at {model_file}")
            
            # Load scaler
            scaler_file = self.model_path / "credit_score_scaler.pkl"
            if scaler_file.exists():
                with open(scaler_file, 'rb') as f:
                    self.scaler = pickle.load(f)
                logger.info(f"Scaler loaded from {scaler_file}")
            
            # Load feature names
            features_file = self.model_path / "credit_score_features.json"
            if features_file.exists():
                with open(features_file, 'r') as f:
                    data = json.load(f)
                    self.feature_names = data.get('features', FEATURE_NAMES)
                logger.info(f"Loaded {len(self.feature_names)} feature names")
            
            # Load metadata
            metadata_file = self.model_path / "credit_score_metadata.json"
            if metadata_file.exists():
                with open(metadata_file, 'r') as f:
                    self.model_metadata = json.load(f)
                logger.info(f"Metadata loaded from {metadata_file}")
            
            self.model_loaded = self.model is not None
            if self.model_loaded:
                logger.info("Credit scoring ML model loaded successfully")
            
        except Exception as e:
            logger.error(f"Error loading ML model: {e}")
            self.model_loaded = False
    
    def calculate_score(
        self,
        user_data: Union[Dict[str, Any], pd.DataFrame],
        return_details: bool = True
    ) -> Union[int, CreditScoreResult]:
        """
        Calculate credit score from user profile data
        
        Args:
            user_data: Dictionary or DataFrame containing user credit information
            return_details: If True, returns full CreditScoreResult; otherwise just the score
            
        Returns:
            Credit score (0-850) or CreditScoreResult with full details
        """
        try:
            if isinstance(user_data, pd.DataFrame):
                # Handle batch scoring
                return self._calculate_batch_score(user_data, return_details)
            
            # Validate input data
            self._validate_user_data(user_data)
            
            # Calculate score using ML or rule-based method
            if self.use_ml_model and self.model_loaded:
                score, factors = self._calculate_ml_score(user_data)
            else:
                score, factors = self._calculate_rule_based_score(user_data)
            
            # Ensure score is within valid range
            score = max(300, min(850, int(score)))
            
            # Get category and recommendations
            category = self.score_to_category(score)
            recommendations = self.get_score_recommendations(score, factors)
            risk_level = SCORE_CATEGORIES.get(category, {}).get("risk", "Unknown")
            
            if return_details:
                return CreditScoreResult(
                    score=score,
                    category=category,
                    factors=factors,
                    recommendations=recommendations,
                    risk_level=risk_level
                )
            return score
            
        except Exception as e:
            logger.error(f"Error calculating credit score: {e}")
            # Return a neutral score in case of error
            if return_details:
                return CreditScoreResult(
                    score=600,
                    category="Fair",
                    factors={},
                    recommendations=["Unable to calculate full credit score. Please check your data."],
                    risk_level="High"
                )
            return 600
    
    def _validate_user_data(self, user_data: Dict[str, Any]) -> None:
        """Validate that required fields are present in user data"""
        # Define minimum required fields
        required_fields = ["monthly_income"]
        
        missing_fields = [f for f in required_fields if f not in user_data]
        if missing_fields:
            logger.warning(f"Missing recommended fields: {missing_fields}")
    
    def _calculate_rule_based_score(
        self,
        user_data: Dict[str, Any]
    ) -> Tuple[int, Dict[str, float]]:
        """
        Calculate credit score using rule-based approach with weighted factors
        
        Returns:
            Tuple of (score, factors_dict)
        """
        factors = {}
        
        # 1. Payment History (35% weight) - Most important
        payment_score = self._calculate_payment_history_score(user_data)
        factors["payment_history_score"] = payment_score
        factors["payment_history_weight"] = self.weights["payment_history"]
        
        # 2. Credit Utilization (30% weight)
        utilization_score = self._calculate_utilization_score(user_data)
        factors["credit_utilization_score"] = utilization_score
        factors["credit_utilization_weight"] = self.weights["credit_utilization"]
        
        # 3. Credit History Length (15% weight)
        history_score = self._calculate_history_length_score(user_data)
        factors["credit_history_score"] = history_score
        factors["credit_history_weight"] = self.weights["credit_history_length"]
        
        # 4. Credit Mix (10% weight)
        mix_score = self._calculate_credit_mix_score(user_data)
        factors["credit_mix_score"] = mix_score
        factors["credit_mix_weight"] = self.weights["credit_mix"]
        
        # 5. New Credit (10% weight)
        new_credit_score = self._calculate_new_credit_score(user_data)
        factors["new_credit_score"] = new_credit_score
        factors["new_credit_weight"] = self.weights["new_credit"]
        
        # 6. Additional Factors
        # Debt-to-Income Ratio (affects multiple categories)
        dti_score = self._calculate_dti_score(user_data)
        factors["debt_to_income_score"] = dti_score
        
        # Employment Stability
        employment_score = self._calculate_employment_score(user_data)
        factors["employment_stability_score"] = employment_score
        
        # Calculate weighted total score
        base_score = (
            payment_score * self.weights["payment_history"] +
            utilization_score * self.weights["credit_utilization"] +
            history_score * self.weights["credit_history_length"] +
            mix_score * self.weights["credit_mix"] +
            new_credit_score * self.weights["new_credit"]
        )
        
        # Adjustments for additional factors
        # DTI affects final score by ±50 points
        dti_adjustment = (dti_score - 50) * 0.5
        
        # Employment affects by ±25 points
        employment_adjustment = (employment_score - 50) * 0.25
        
        final_score = base_score + dti_adjustment + employment_adjustment
        
        # Scale to 300-850 range (FICO/CIBIL style)
        # Raw score is 0-100, map to 300-850
        scaled_score = 300 + (final_score / 100) * 550
        
        # Add factor details for transparency
        factors["raw_score"] = final_score
        factors["dti_adjustment"] = dti_adjustment
        factors["employment_adjustment"] = employment_adjustment
        factors["total_accounts"] = user_data.get("num_credit_accounts", 0)
        factors["active_accounts"] = user_data.get("num_active_accounts", 0)
        
        return int(scaled_score), factors
    
    def _calculate_ml_score(
        self,
        user_data: Dict[str, Any]
    ) -> Tuple[int, Dict[str, float]]:
        """
        Calculate credit score using trained ML model
        
        Returns:
            Tuple of (score, factors_dict)
        """
        try:
            # Extract features
            features = self._extract_features(user_data)
            
            # Create feature vector
            feature_vector = np.array([
                features.get(f, 0.0) for f in self.feature_names
            ]).reshape(1, -1)
            
            # Scale features
            if self.scaler:
                feature_vector = self.scaler.transform(feature_vector)
            
            # Predict score
            raw_score = self.model.predict(feature_vector)[0]
            
            # Scale to 300-850 range if needed
            if raw_score < 100:  # Model outputs 0-100
                score = 300 + raw_score * 5.5
            else:
                score = raw_score
            
            # Get feature importance if available
            factors = features.copy()
            if hasattr(self.model, 'feature_importances_'):
                importances = self.model.feature_importances_
                factors["feature_importances"] = dict(
                    zip(self.feature_names, importances.tolist())
                )
            
            return int(score), factors
            
        except Exception as e:
            logger.error(f"ML prediction error: {e}")
            # Fallback to rule-based
            return self._calculate_rule_based_score(user_data)
    
    def _calculate_batch_score(
        self,
        user_data_df: pd.DataFrame,
        return_details: bool = True
    ) -> Union[List[int], List[CreditScoreResult]]:
        """
        Calculate scores for multiple users (batch processing)
        
        Args:
            user_data_df: DataFrame with user data rows
            return_details: Whether to return full details or just scores
            
        Returns:
            List of scores or CreditScoreResults
        """
        results = []
        
        for _, row in user_data_df.iterrows():
            user_dict = row.to_dict()
            result = self.calculate_score(user_dict, return_details)
            results.append(result)
        
        return results
    
    def _calculate_payment_history_score(self, user_data: Dict[str, Any]) -> float:
        """
        Calculate payment history score (0-100)
        
        Factors:
        - On-time payment percentage
        - Number and severity of delinquencies
        - Time since last delinquency
        """
        score = 100.0  # Start with perfect score
        
        # Delinquency penalties
        delinq_30d = user_data.get("num_delinquencies_30d", 0)
        delinq_60d = user_data.get("num_delinquencies_60d", 0)
        delinq_90d = user_data.get("num_delinquencies_90d", 0)
        
        # Severe penalties for serious delinquencies
        score -= delinq_30d * 2  # -2 points per 30-day late
        score -= delinq_60d * 5  # -5 points per 60-day late
        score -= delinq_90d * 15  # -15 points per 90-day late
        
        # Worst delinquency status penalty
        worst_status = user_data.get("worst_delinquency_status", 0)
        if worst_status >= 120:  # 120+ days past due
            score -= 30
        elif worst_status >= 90:
            score -= 25
        elif worst_status >= 60:
            score -= 15
        elif worst_status >= 30:
            score -= 10
        
        # On-time payment percentage
        on_time_pct = user_data.get("on_time_payment_percentage", 100)
        if on_time_pct < 95:
            score -= (95 - on_time_pct) * 0.5
        
        # Recent payment behavior (last 12 months)
        recent_delinquencies = user_data.get("recent_delinquencies_12m", 0)
        score -= recent_delinquencies * 8
        
        return max(0, min(100, score))
    
    def _calculate_utilization_score(self, user_data: Dict[str, Any]) -> float:
        """
        Calculate credit utilization score (0-100)
        
        Lower utilization is better. Ideal is 1-10%.
        0% can actually be slightly negative (shows no usage).
        """
        total_limit = user_data.get("total_credit_limit", 0)
        total_used = user_data.get("total_credit_used", 0)
        
        if total_limit <= 0:
            return 50.0  # Neutral score if no credit history
        
        utilization_ratio = total_used / total_limit
        
        # Score based on utilization bands
        if utilization_ratio == 0:
            score = 85  # Good but not perfect (no usage pattern)
        elif utilization_ratio <= 0.10:
            score = 100  # Excellent
        elif utilization_ratio <= 0.30:
            score = 90 - (utilization_ratio - 0.10) * 100  # 90 down to 70
        elif utilization_ratio <= 0.50:
            score = 70 - (utilization_ratio - 0.30) * 150  # 70 down to 40
        elif utilization_ratio <= 0.75:
            score = 40 - (utilization_ratio - 0.50) * 120  # 40 down to 10
        else:
            score = max(0, 10 - (utilization_ratio - 0.75) * 40)
        
        return score
    
    def _calculate_history_length_score(self, user_data: Dict[str, Any]) -> float:
        """
        Calculate credit history length score (0-100)
        
        Longer history is generally better (up to a point).
        """
        history_months = user_data.get("credit_history_months", 0)
        avg_account_age = user_data.get("avg_account_age_months", history_months)
        
        # Use average account age if available, otherwise total history
        effective_months = max(history_months, avg_account_age)
        
        # Score curve: rapid increase up to 5 years, then gradual
        if effective_months < 6:
            score = effective_months * 3  # 0-18
        elif effective_months < 24:
            score = 18 + (effective_months - 6) * 2  # 18-54
        elif effective_months < 60:
            score = 54 + (effective_months - 24) * 1  # 54-88
        elif effective_months < 120:
            score = 88 + (effective_months - 60) * 0.2  # 88-100
        else:
            score = 100
        
        return min(100, score)
    
    def _calculate_credit_mix_score(self, user_data: Dict[str, Any]) -> float:
        """
        Calculate credit mix score (0-100)
        
        Having a diverse mix of credit types is positive:
        - Revolving (credit cards)
        - Installment (personal loans, auto loans)
        - Mortgage
        """
        num_loan_types = user_data.get("num_loan_types", 0)
        num_accounts = user_data.get("num_credit_accounts", 0)
        
        if num_accounts == 0:
            return 50.0  # Neutral for no history
        
        # Base score on number of different loan types
        if num_loan_types >= 3:
            base_score = 100
        elif num_loan_types == 2:
            base_score = 85
        elif num_loan_types == 1:
            base_score = 70
        else:
            base_score = 50
        
        # Slight bonus for having multiple accounts of same type
        if num_accounts >= 3 and num_loan_types >= 2:
            base_score = min(100, base_score + 5)
        
        return base_score
    
    def _calculate_new_credit_score(self, user_data: Dict[str, Any]) -> float:
        """
        Calculate new credit inquiry score (0-100)
        
        Too many recent inquiries is negative.
        """
        inquiries_6m = user_data.get("recent_inquiries_6m", 0)
        inquiries_12m = user_data.get("recent_inquiries_12m", 0)
        accounts_opened_12m = user_data.get("num_accounts_opened_12m", 0)
        
        score = 100.0
        
        # Penalize recent inquiries (hard pulls)
        if inquiries_6m >= 4:
            score -= 30
        elif inquiries_6m >= 2:
            score -= 15
        elif inquiries_6m == 1:
            score -= 5
        
        # Additional penalty for 12-month inquiries
        if inquiries_12m >= 6:
            score -= 15
        elif inquiries_12m >= 4:
            score -= 8
        
        # Penalize opening many new accounts
        if accounts_opened_12m >= 4:
            score -= 20
        elif accounts_opened_12m >= 2:
            score -= 10
        
        return max(0, score)
    
    def _calculate_dti_score(self, user_data: Dict[str, Any]) -> float:
        """
        Calculate debt-to-income ratio score (0-100)
        
        Lower DTI is better. Below 20% is excellent, above 50% is concerning.
        """
        monthly_income = user_data.get("monthly_income", 0)
        monthly_debt = user_data.get("monthly_debt_payments", 0)
        
        if monthly_income <= 0:
            return 50.0
        
        dti_ratio = monthly_debt / monthly_income
        
        # Score based on DTI bands
        if dti_ratio <= 0.20:
            return 100
        elif dti_ratio <= 0.30:
            return 90 - (dti_ratio - 0.20) * 200  # 90 to 70
        elif dti_ratio <= 0.40:
            return 70 - (dti_ratio - 0.30) * 300  # 70 to 40
        elif dti_ratio <= 0.50:
            return 40 - (dti_ratio - 0.40) * 300  # 40 to 10
        else:
            return max(0, 10 - (dti_ratio - 0.50) * 50)
    
    def _calculate_employment_score(self, user_data: Dict[str, Any]) -> float:
        """
        Calculate employment stability score (0-100)
        
        Considers employment length, employment type, and stability.
        """
        employment_years = user_data.get("employment_years", 0)
        employment_type = user_data.get("employment_type", "unknown")
        
        # Base score from employment length
        if employment_years >= 10:
            score = 100
        elif employment_years >= 5:
            score = 85 + (employment_years - 5) * 3  # 85-100
        elif employment_years >= 2:
            score = 65 + (employment_years - 2) * 6.67  # 65-85
        elif employment_years >= 1:
            score = 50 + (employment_years - 1) * 15  # 50-65
        else:
            score = 40
        
        # Employment type adjustments
        type_multipliers = {
            "salaried": 1.0,
            "government": 1.05,
            "permanent": 1.0,
            "self-employed": 0.9,
            "business": 0.9,
            "contract": 0.85,
            "temporary": 0.8,
            "unemployed": 0.5,
        }
        
        multiplier = type_multipliers.get(employment_type.lower(), 0.9)
        score = score * multiplier
        
        return min(100, score)
    
    def _extract_features(self, user_data: Dict[str, Any]) -> Dict[str, float]:
        """
        Extract and normalize features for ML model
        
        Args:
            user_data: Raw user data dictionary
            
        Returns:
            Dictionary of normalized features
        """
        features = {}
        
        # Payment history features
        features["payment_history_score"] = self._calculate_payment_history_score(user_data)
        features["num_delinquencies_30d"] = float(user_data.get("num_delinquencies_30d", 0))
        features["num_delinquencies_60d"] = float(user_data.get("num_delinquencies_60d", 0))
        features["num_delinquencies_90d"] = float(user_data.get("num_delinquencies_90d", 0))
        features["worst_delinquency_status"] = float(user_data.get("worst_delinquency_status", 0))
        
        # Credit utilization
        total_limit = user_data.get("total_credit_limit", 1)
        total_used = user_data.get("total_credit_used", 0)
        features["credit_utilization_ratio"] = total_used / total_limit if total_limit > 0 else 0
        features["total_credit_limit"] = float(total_limit)
        features["total_credit_used"] = float(total_used)
        
        # Credit history
        features["credit_history_months"] = float(user_data.get("credit_history_months", 0))
        features["avg_account_age_months"] = float(user_data.get("avg_account_age_months", 0))
        
        # Credit mix
        features["num_credit_accounts"] = float(user_data.get("num_credit_accounts", 0))
        features["num_active_accounts"] = float(user_data.get("num_active_accounts", 0))
        features["num_loan_types"] = float(user_data.get("num_loan_types", 0))
        
        # New credit
        features["recent_inquiries_6m"] = float(user_data.get("recent_inquiries_6m", 0))
        features["recent_inquiries_12m"] = float(user_data.get("recent_inquiries_12m", 0))
        features["num_accounts_opened_12m"] = float(user_data.get("num_accounts_opened_12m", 0))
        
        # Financial
        monthly_income = user_data.get("monthly_income", 1)
        monthly_debt = user_data.get("monthly_debt_payments", 0)
        features["debt_to_income_ratio"] = monthly_debt / monthly_income if monthly_income > 0 else 0
        features["monthly_income"] = float(monthly_income)
        features["monthly_debt_payments"] = float(monthly_debt)
        
        # Employment
        features["employment_years"] = float(user_data.get("employment_years", 0))
        
        return features
    
    def get_score_factors(self, user_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Get detailed breakdown of factors affecting the credit score
        
        Args:
            user_data: User profile data
            
        Returns:
            Dictionary with factor details and impact analysis
        """
        factors = {}
        
        # Calculate individual component scores
        factors["payment_history"] = {
            "score": self._calculate_payment_history_score(user_data),
            "weight": self.weights["payment_history"],
            "weighted_impact": self._calculate_payment_history_score(user_data) * self.weights["payment_history"],
            "details": {
                "delinquencies_30d": user_data.get("num_delinquencies_30d", 0),
                "delinquencies_60d": user_data.get("num_delinquencies_60d", 0),
                "delinquencies_90d": user_data.get("num_delinquencies_90d", 0),
                "worst_delinquency": user_data.get("worst_delinquency_status", 0),
            },
            "status": self._get_factor_status(self._calculate_payment_history_score(user_data))
        }
        
        factors["credit_utilization"] = {
            "score": self._calculate_utilization_score(user_data),
            "weight": self.weights["credit_utilization"],
            "weighted_impact": self._calculate_utilization_score(user_data) * self.weights["credit_utilization"],
            "details": {
                "total_limit": user_data.get("total_credit_limit", 0),
                "total_used": user_data.get("total_credit_used", 0),
                "utilization_ratio": self._calculate_utilization_ratio(user_data),
            },
            "status": self._get_factor_status(self._calculate_utilization_score(user_data))
        }
        
        factors["credit_history_length"] = {
            "score": self._calculate_history_length_score(user_data),
            "weight": self.weights["credit_history_length"],
            "weighted_impact": self._calculate_history_length_score(user_data) * self.weights["credit_history_length"],
            "details": {
                "history_months": user_data.get("credit_history_months", 0),
                "avg_account_age": user_data.get("avg_account_age_months", 0),
            },
            "status": self._get_factor_status(self._calculate_history_length_score(user_data))
        }
        
        factors["credit_mix"] = {
            "score": self._calculate_credit_mix_score(user_data),
            "weight": self.weights["credit_mix"],
            "weighted_impact": self._calculate_credit_mix_score(user_data) * self.weights["credit_mix"],
            "details": {
                "num_accounts": user_data.get("num_credit_accounts", 0),
                "num_loan_types": user_data.get("num_loan_types", 0),
            },
            "status": self._get_factor_status(self._calculate_credit_mix_score(user_data))
        }
        
        factors["new_credit"] = {
            "score": self._calculate_new_credit_score(user_data),
            "weight": self.weights["new_credit"],
            "weighted_impact": self._calculate_new_credit_score(user_data) * self.weights["new_credit"],
            "details": {
                "inquiries_6m": user_data.get("recent_inquiries_6m", 0),
                "inquiries_12m": user_data.get("recent_inquiries_12m", 0),
                "accounts_opened_12m": user_data.get("num_accounts_opened_12m", 0),
            },
            "status": self._get_factor_status(self._calculate_new_credit_score(user_data))
        }
        
        # Additional factors
        factors["debt_to_income"] = {
            "score": self._calculate_dti_score(user_data),
            "details": {
                "monthly_income": user_data.get("monthly_income", 0),
                "monthly_debt": user_data.get("monthly_debt_payments", 0),
                "dti_ratio": self._calculate_dti_ratio(user_data),
            },
            "status": self._get_factor_status(self._calculate_dti_score(user_data))
        }
        
        factors["employment_stability"] = {
            "score": self._calculate_employment_score(user_data),
            "details": {
                "employment_years": user_data.get("employment_years", 0),
                "employment_type": user_data.get("employment_type", "unknown"),
            },
            "status": self._get_factor_status(self._calculate_employment_score(user_data))
        }
        
        # Identify strongest and weakest factors
        factor_scores = {
            k: v["score"] for k, v in factors.items() if "score" in v
        }
        
        if factor_scores:
            factors["strongest_factor"] = max(factor_scores, key=factor_scores.get)
            factors["weakest_factor"] = min(factor_scores, key=factor_scores.get)
        
        return factors
    
    def _calculate_utilization_ratio(self, user_data: Dict[str, Any]) -> float:
        """Calculate credit utilization ratio"""
        total_limit = user_data.get("total_credit_limit", 0)
        total_used = user_data.get("total_credit_used", 0)
        if total_limit > 0:
            return total_used / total_limit
        return 0.0
    
    def _calculate_dti_ratio(self, user_data: Dict[str, Any]) -> float:
        """Calculate debt-to-income ratio"""
        monthly_income = user_data.get("monthly_income", 0)
        monthly_debt = user_data.get("monthly_debt_payments", 0)
        if monthly_income > 0:
            return monthly_debt / monthly_income
        return 0.0
    
    def _get_factor_status(self, score: float) -> str:
        """Get status label based on score"""
        if score >= 80:
            return "Excellent"
        elif score >= 60:
            return "Good"
        elif score >= 40:
            return "Fair"
        else:
            return "Poor"
    
    def get_score_recommendations(
        self,
        score: int,
        factors: Optional[Dict[str, float]] = None
    ) -> List[str]:
        """
        Get personalized recommendations to improve credit score
        
        Args:
            score: Current credit score
            factors: Optional factor details from get_score_factors
            
        Returns:
            List of recommendation strings
        """
        recommendations = []
        
        # Score-based recommendations
        if score < 600:
            recommendations.append(
                "Your credit score needs significant improvement. Focus on making all payments on time."
            )
        elif score < 650:
            recommendations.append(
                "Your credit score is below average. Work on reducing outstanding debt and avoiding late payments."
            )
        elif score < 700:
            recommendations.append(
                "Your credit score is fair. Small improvements in payment history and utilization can boost your score."
            )
        elif score < 750:
            recommendations.append(
                "Your credit score is good. Maintain your current habits to reach excellent status."
            )
        else:
            recommendations.append(
                "Excellent credit score! Continue your responsible credit behavior to maintain it."
            )
        
        # Factor-specific recommendations
        if factors:
            # Payment history recommendations
            payment_score = factors.get("payment_history_score", 100)
            if payment_score < 70:
                recommendations.extend([
                    "Set up automatic payments to avoid missing due dates.",
                    "Contact creditors immediately if you anticipate payment difficulties.",
                ])
            
            # Utilization recommendations
            util_score = factors.get("credit_utilization_score", 100)
            if util_score < 70:
                recommendations.extend([
                    "Aim to keep credit card balances below 30% of your credit limit.",
                    "Consider requesting a credit limit increase to improve utilization ratio.",
                    "Spread purchases across multiple cards to keep individual utilization low.",
                ])
            
            # Credit history recommendations
            history_score = factors.get("credit_history_score", 0)
            if history_score < 50:
                recommendations.append(
                    "Keep older credit accounts open to build a longer credit history."
                )
            
            # Credit mix recommendations
            mix_score = factors.get("credit_mix_score", 50)
            if mix_score < 60:
                recommendations.append(
                    "Consider diversifying your credit types (e.g., add a small personal loan if you only have credit cards)."
                )
            
            # New credit recommendations
            new_credit_score = factors.get("new_credit_score", 100)
            if new_credit_score < 70:
                recommendations.extend([
                    "Avoid applying for multiple credit accounts in a short period.",
                    "Space out credit applications by at least 6 months.",
                ])
            
            # DTI recommendations
            dti_score = factors.get("debt_to_income_score", 50)
            if dti_score < 60:
                recommendations.extend([
                    "Focus on paying down existing debt to improve your debt-to-income ratio.",
                    "Consider consolidating high-interest debt to reduce monthly payments.",
                ])
        
        # General recommendations
        general_tips = [
            "Check your credit report regularly for errors and dispute any inaccuracies.",
            "Maintain a mix of secured (home/auto) and unsecured (credit cards) credit.",
            "Avoid closing old credit cards as they contribute to your credit history length.",
        ]
        
        # Add general tips if we don't have many specific recommendations
        if len(recommendations) < 3:
            recommendations.extend(general_tips[:3 - len(recommendations)])
        
        return recommendations
    
    def score_to_category(self, score: int) -> str:
        """
        Convert credit score to category
        
        Args:
            score: Credit score (0-850)
            
        Returns:
            Category string: Excellent, Very Good, Good, Fair, Poor, or No Score
        """
        for category, info in SCORE_CATEGORIES.items():
            if info["min"] <= score <= info["max"]:
                return category
        return "No Score"
    
    def get_category_info(self, category: str) -> Dict[str, Any]:
        """
        Get detailed information about a score category
        
        Args:
            category: Score category name
            
        Returns:
            Dictionary with category details
        """
        return SCORE_CATEGORIES.get(category, {
            "min": 0,
            "max": 299,
            "color": "#6c757d",
            "risk": "Unknown"
        })
    
    def save_model(self, model_name: str = "credit_scorer") -> Dict[str, str]:
        """
        Save the current ML model and configuration to disk
        
        Args:
            model_name: Name for the saved model
            
        Returns:
            Dictionary with saved file paths
        """
        try:
            self.model_path.mkdir(parents=True, exist_ok=True)
            saved_files = {}
            
            # Save ML model if available
            if self.model is not None:
                model_file = self.model_path / f"{model_name}_model.pkl"
                with open(model_file, 'wb') as f:
                    pickle.dump(self.model, f)
                saved_files["model"] = str(model_file)
                logger.info(f"Model saved to {model_file}")
            
            # Save scaler
            if self.scaler is not None:
                scaler_file = self.model_path / f"{model_name}_scaler.pkl"
                with open(scaler_file, 'wb') as f:
                    pickle.dump(self.scaler, f)
                saved_files["scaler"] = str(scaler_file)
                logger.info(f"Scaler saved to {scaler_file}")
            
            # Save feature names
            features_file = self.model_path / f"{model_name}_features.json"
            with open(features_file, 'w') as f:
                json.dump({
                    "features": self.feature_names,
                    "saved_at": datetime.utcnow().isoformat()
                }, f, indent=2)
            saved_files["features"] = str(features_file)
            
            # Save configuration
            config_file = self.model_path / f"{model_name}_config.json"
            with open(config_file, 'w') as f:
                json.dump({
                    "weights": self.weights,
                    "use_ml_model": self.use_ml_model,
                    "score_categories": SCORE_CATEGORIES,
                    "saved_at": datetime.utcnow().isoformat()
                }, f, indent=2)
            saved_files["config"] = str(config_file)
            
            # Save metadata
            metadata = {
                "model_name": model_name,
                "version": "1.0.0",
                "saved_at": datetime.utcnow().isoformat(),
                "use_ml_model": self.use_ml_model,
                "model_type": type(self.model).__name__ if self.model else "rule_based",
            }
            metadata_file = self.model_path / f"{model_name}_metadata.json"
            with open(metadata_file, 'w') as f:
                json.dump(metadata, f, indent=2)
            saved_files["metadata"] = str(metadata_file)
            
            logger.info(f"All model files saved to {self.model_path}")
            return saved_files
            
        except Exception as e:
            logger.error(f"Error saving model: {e}")
            raise
    
    def load_model(self, model_name: str = "credit_scorer") -> bool:
        """
        Load a saved ML model and configuration
        
        Args:
            model_name: Name of the saved model to load
            
        Returns:
            True if successful, False otherwise
        """
        try:
            # Load configuration
            config_file = self.model_path / f"{model_name}_config.json"
            if config_file.exists():
                with open(config_file, 'r') as f:
                    config = json.load(f)
                    self.weights = config.get("weights", DEFAULT_WEIGHTS)
                    self.use_ml_model = config.get("use_ml_model", False)
            
            # Reload ML components if needed
            if self.use_ml_model:
                self._load_model()
            
            logger.info(f"Model configuration loaded from {self.model_path}")
            return True
            
        except Exception as e:
            logger.error(f"Error loading model configuration: {e}")
            return False
    
    def train_model(
        self,
        X: pd.DataFrame,
        y: pd.Series,
        model_type: str = "gradient_boosting",
        test_size: float = 0.2,
        random_state: int = 42
    ) -> Dict[str, Any]:
        """
        Train an ML model on historical credit data
        
        Args:
            X: Feature DataFrame
            y: Target scores (0-850 or 0-100)
            model_type: Type of model ('gradient_boosting', 'random_forest', 'linear')
            test_size: Fraction of data to use for testing
            random_state: Random seed for reproducibility
            
        Returns:
            Dictionary with training results and metrics
        """
        from sklearn.model_selection import train_test_split
        from sklearn.metrics import mean_squared_error, mean_absolute_error, r2_score
        
        try:
            # Split data
            X_train, X_test, y_train, y_test = train_test_split(
                X, y, test_size=test_size, random_state=random_state
            )
            
            # Initialize scaler
            self.scaler = StandardScaler()
            X_train_scaled = self.scaler.fit_transform(X_train)
            X_test_scaled = self.scaler.transform(X_test)
            
            # Initialize model
            if model_type == "gradient_boosting":
                self.model = GradientBoostingRegressor(
                    n_estimators=100,
                    learning_rate=0.1,
                    max_depth=4,
                    random_state=random_state
                )
            elif model_type == "random_forest":
                self.model = RandomForestRegressor(
                    n_estimators=100,
                    max_depth=10,
                    random_state=random_state
                )
            elif model_type == "linear":
                self.model = LinearRegression()
            else:
                raise ValueError(f"Unknown model type: {model_type}")
            
            # Train
            logger.info(f"Training {model_type} model...")
            self.model.fit(X_train_scaled, y_train)
            
            # Evaluate
            y_pred = self.model.predict(X_test_scaled)
            
            metrics = {
                "mse": mean_squared_error(y_test, y_pred),
                "rmse": np.sqrt(mean_squared_error(y_test, y_pred)),
                "mae": mean_absolute_error(y_test, y_pred),
                "r2": r2_score(y_test, y_pred)
            }
            
            self.model_loaded = True
            self.use_ml_model = True
            self.feature_names = list(X.columns)
            
            self.model_metadata = {
                "model_type": model_type,
                "training_samples": len(X_train),
                "test_samples": len(X_test),
                "metrics": metrics,
                "trained_at": datetime.utcnow().isoformat()
            }
            
            logger.info(f"Model training complete. RMSE: {metrics['rmse']:.2f}")
            
            return {
                "success": True,
                "metrics": metrics,
                "model_type": model_type,
                "feature_count": len(self.feature_names)
            }
            
        except Exception as e:
            logger.error(f"Model training error: {e}")
            return {
                "success": False,
                "error": str(e)
            }
    
    def get_model_info(self) -> Dict[str, Any]:
        """Get information about the current model"""
        return {
            "use_ml_model": self.use_ml_model,
            "model_loaded": self.model_loaded,
            "model_type": type(self.model).__name__ if self.model else "rule_based",
            "feature_count": len(self.feature_names),
            "weights": self.weights,
            "metadata": self.model_metadata
        }


# Singleton instance
_credit_scorer = None


def get_credit_scorer(
    use_ml: bool = False,
    model_path: Optional[str] = None
) -> CreditScorer:
    """
    Get or create singleton CreditScorer instance
    
    Args:
        use_ml: Whether to use ML model
        model_path: Path to model directory
        
    Returns:
        CreditScorer instance
    """
    global _credit_scorer
    if _credit_scorer is None:
        _credit_scorer = CreditScorer(
            use_ml_model=use_ml,
            model_path=model_path
        )
    return _credit_scorer


def calculate_credit_score(
    user_data: Dict[str, Any],
    return_details: bool = True
) -> Union[int, CreditScoreResult]:
    """
    Quick function to calculate credit score
    
    Usage:
        result = calculate_credit_score({
            "monthly_income": 50000,
            "total_credit_limit": 100000,
            "total_credit_used": 20000,
            "payment_history_score": 95,
            ...
        })
    """
    scorer = get_credit_scorer()
    return scorer.calculate_score(user_data, return_details)


def batch_calculate_credit_scores(
    users_data: List[Dict[str, Any]],
    return_details: bool = True
) -> List[Union[int, CreditScoreResult]]:
    """
    Calculate credit scores for multiple users
    
    Args:
        users_data: List of user data dictionaries
        return_details: Whether to return full details
        
    Returns:
        List of scores or CreditScoreResults
    """
    scorer = get_credit_scorer()
    df = pd.DataFrame(users_data)
    return scorer.calculate_score(df, return_details)
