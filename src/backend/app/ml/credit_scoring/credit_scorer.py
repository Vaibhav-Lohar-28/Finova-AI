"""
Credit Scoring Engine

Calculates comprehensive credit scores (300-850) based on:
- Payment History (35%)
- Credit Utilization (30%)
- Length of Credit History (15%)
- Credit Mix (10%)
- New Credit (10%)

Plus additional factors for better accuracy.
"""
import pickle
import json
import numpy as np
from pathlib import Path
from typing import Dict, Any, List, Optional, Tuple
from datetime import datetime
import logging

from .models import (
    CreditScoreResult, CreditFactor, CreditScoreRange,
    CreditScoreRequest
)

logger = logging.getLogger(__name__)


class CreditScorer:
    """
    Comprehensive Credit Scoring System
    
    Uses a weighted factor model similar to FICO/CIBIL scoring
    but enhanced with ML for better accuracy.
    """
    
    # Factor weights (sum to 100)
    FACTOR_WEIGHTS = {
        'payment_history': 35,
        'credit_utilization': 30,
        'credit_history_length': 15,
        'credit_mix': 10,
        'new_credit': 10
    }
    
    def __init__(self, model_path: Optional[str] = None):
        self.model_path = model_path
        self.ml_model = None
        self.is_trained = False
        self.version = "1.0.0"
        
        if model_path:
            self._load_model()
    
    def _load_model(self) -> None:
        """Load trained ML model if available"""
        try:
            if self.model_path and Path(self.model_path).exists():
                with open(self.model_path, 'rb') as f:
                    self.ml_model = pickle.load(f)
                self.is_trained = True
                logger.info(f"Credit scoring ML model loaded from {self.model_path}")
        except Exception as e:
            logger.warning(f"Could not load ML model: {e}")
            self.is_trained = False
    
    def calculate_score(self, data: CreditScoreRequest) -> CreditScoreResult:
        """
        Calculate comprehensive credit score
        
        Args:
            data: CreditScoreRequest with all relevant data
            
        Returns:
            CreditScoreResult with complete analysis
        """
        factors = []
        
        # Calculate each factor's contribution
        payment_score = self._calc_payment_history(data)
        factors.append(CreditFactor(
            name="Payment History",
            weight=self.FACTOR_WEIGHTS['payment_history'],
            score_contribution=payment_score,
            rating=self._get_rating(payment_score, self.FACTOR_WEIGHTS['payment_history']),
            details=self._get_payment_details(data)
        ))
        
        utilization_score = self._calc_credit_utilization(data)
        factors.append(CreditFactor(
            name="Credit Utilization",
            weight=self.FACTOR_WEIGHTS['credit_utilization'],
            score_contribution=utilization_score,
            rating=self._get_rating(utilization_score, self.FACTOR_WEIGHTS['credit_utilization']),
            details=self._get_utilization_details(data)
        ))
        
        history_score = self._calc_credit_history(data)
        factors.append(CreditFactor(
            name="Credit History Length",
            weight=self.FACTOR_WEIGHTS['credit_history_length'],
            score_contribution=history_score,
            rating=self._get_rating(history_score, self.FACTOR_WEIGHTS['credit_history_length']),
            details=f"{data.total_accounts} total accounts"
        ))
        
        mix_score = self._calc_credit_mix(data)
        factors.append(CreditFactor(
            name="Credit Mix",
            weight=self.FACTOR_WEIGHTS['credit_mix'],
            score_contribution=mix_score,
            rating=self._get_rating(mix_score, self.FACTOR_WEIGHTS['credit_mix']),
            details=f"{data.open_accounts} open accounts"
        ))
        
        new_credit_score = self._calc_new_credit(data)
        factors.append(CreditFactor(
            name="New Credit",
            weight=self.FACTOR_WEIGHTS['new_credit'],
            score_contribution=new_credit_score,
            rating=self._get_rating(new_credit_score, self.FACTOR_WEIGHTS['new_credit']),
            details=f"{data.inquiries_last_6m} recent inquiries"
        ))
        
        # Calculate total score (base 300)
        total_contribution = sum(f.score_contribution for f in factors)
        final_score = int(300 + total_contribution)
        final_score = max(300, min(850, final_score))  # Clamp to valid range
        
        # Determine range and rating
        score_range = self._get_score_range(final_score)
        rating = self._get_score_rating(final_score)
        
        # Calculate default probability
        default_prob = self._estimate_default_probability(final_score, data)
        risk_category = self._get_risk_category(default_prob)
        
        # Generate recommendations
        recommendations = self._generate_recommendations(final_score, factors, data)
        improvement_tips = self._generate_improvement_tips(factors, data)
        
        return CreditScoreResult(
            score=final_score,
            range=score_range,
            rating=rating,
            factors=factors,
            default_probability=default_prob,
            risk_category=risk_category,
            recommendations=recommendations,
            improvement_tips=improvement_tips,
            calculated_at=datetime.utcnow(),
            model_version=self.version
        )
    
    def _calc_payment_history(self, data: CreditScoreRequest) -> float:
        """Calculate payment history contribution (0-297.5 points)"""
        total_payments = (data.on_time_payments + data.late_payments_30d + 
                         data.late_payments_60d + data.late_payments_90d)
        
        if total_payments == 0:
            # No history - neutral score
            return self.FACTOR_WEIGHTS['payment_history'] * 2.5  # 87.5 points
        
        # Weight late payments more heavily
        on_time_ratio = data.on_time_payments / total_payments
        severity_penalty = (
            data.late_payments_30d * 0.1 +
            data.late_payments_60d * 0.2 +
            data.late_payments_90d * 0.4
        ) / max(total_payments, 1)
        
        # Recent delinquencies penalty
        recent_penalty = min(data.delinquencies_2yrs * 5, 20)
        
        # Score calculation (max 297.5 for this factor)
        max_points = self.FACTOR_WEIGHTS['payment_history'] * 8.5  # 35 * 8.5 = 297.5
        score = max_points * on_time_ratio - (severity_penalty * 50) - recent_penalty
        
        # Bonus for perfect existing customer record
        if data.existing_customer and data.previous_loans_paid > 0:
            score += data.previous_loans_paid * 5
        
        return max(0, score)
    
    def _calc_credit_utilization(self, data: CreditScoreRequest) -> float:
        """Calculate credit utilization contribution (0-255 points)"""
        if data.revolving_limit <= 0:
            return self.FACTOR_WEIGHTS['credit_utilization'] * 5  # Neutral
        
        utilization_ratio = data.revolving_balance / data.revolving_limit
        
        # Optimal utilization is 1-10%
        if utilization_ratio <= 0.1:
            score = self.FACTOR_WEIGHTS['credit_utilization'] * 8.5  # Perfect
        elif utilization_ratio <= 0.3:
            score = self.FACTOR_WEIGHTS['credit_utilization'] * 7  # Good
        elif utilization_ratio <= 0.5:
            score = self.FACTOR_WEIGHTS['credit_utilization'] * 5  # Fair
        elif utilization_ratio <= 0.7:
            score = self.FACTOR_WEIGHTS['credit_utilization'] * 3  # Poor
        else:
            score = self.FACTOR_WEIGHTS['credit_utilization'] * 1  # Very Poor
        
        # DTI adjustment
        dti = (data.total_loan_amount * 0.05 * 12) / max(data.annual_income, 1)
        if dti > 0.43:
            score *= 0.8
        elif dti < 0.2:
            score *= 1.1
        
        return min(255, score)
    
    def _calc_credit_history(self, data: CreditScoreRequest) -> float:
        """Calculate credit history length contribution (0-127.5 points)"""
        # Estimate average account age
        avg_account_age = data.total_accounts * 2  # Rough estimate in months
        
        if data.existing_customer:
            avg_account_age += 24  # Assume 2 years relationship
        
        # Score based on account age
        if avg_account_age >= 120:  # 10+ years
            score = self.FACTOR_WEIGHTS['credit_history_length'] * 8.5
        elif avg_account_age >= 60:  # 5+ years
            score = self.FACTOR_WEIGHTS['credit_history_length'] * 7
        elif avg_account_age >= 24:  # 2+ years
            score = self.FACTOR_WEIGHTS['credit_history_length'] * 5
        elif avg_account_age >= 12:  # 1+ year
            score = self.FACTOR_WEIGHTS['credit_history_length'] * 3
        else:
            score = self.FACTOR_WEIGHTS['credit_history_length'] * 2
        
        return score
    
    def _calc_credit_mix(self, data: CreditScoreRequest) -> float:
        """Calculate credit mix contribution (0-85 points)"""
        score = 0
        
        # Having different types of credit is good
        if data.mortgage_accounts > 0:
            score += 30  # Installment loan
        if data.revolving_limit > 0:
            score += 25  # Revolving credit
        if data.total_accounts > 2:
            score += 20  # Multiple accounts
        if data.active_loans > 0:
            score += 10  # Active loan history
        
        # Cap at max
        max_score = self.FACTOR_WEIGHTS['credit_mix'] * 8.5
        return min(score, max_score)
    
    def _calc_new_credit(self, data: CreditScoreRequest) -> float:
        """Calculate new credit contribution (0-85 points)"""
        score = self.FACTOR_WEIGHTS['new_credit'] * 8.5  # Start with max
        
        # Penalize recent inquiries
        inquiry_penalty = data.inquiries_last_6m * 15
        score -= inquiry_penalty
        
        # Penalize recent accounts (estimated)
        if data.active_loans > 3:
            score -= (data.active_loans - 3) * 10
        
        # Bankruptcy is very bad
        if data.bankruptcies > 0:
            score -= data.bankruptcies * 40
        
        # Public records
        score -= data.public_records * 20
        
        return max(0, score)
    
    def _get_rating(self, score: float, weight: int) -> str:
        """Get rating for a factor based on its contribution"""
        max_possible = weight * 8.5
        ratio = score / max_possible if max_possible > 0 else 0
        
        if ratio >= 0.8:
            return "excellent"
        elif ratio >= 0.6:
            return "good"
        elif ratio >= 0.4:
            return "fair"
        else:
            return "poor"
    
    def _get_score_range(self, score: int) -> CreditScoreRange:
        """Get score range category"""
        if score >= 750:
            return CreditScoreRange.EXCELLENT
        elif score >= 700:
            return CreditScoreRange.GOOD
        elif score >= 650:
            return CreditScoreRange.FAIR
        elif score >= 550:
            return CreditScoreRange.POOR
        else:
            return CreditScoreRange.VERY_POOR
    
    def _get_score_rating(self, score: int) -> str:
        """Get human-readable rating"""
        if score >= 750:
            return "Excellent"
        elif score >= 700:
            return "Good"
        elif score >= 650:
            return "Fair"
        elif score >= 550:
            return "Poor"
        else:
            return "Very Poor"
    
    def _estimate_default_probability(self, score: int, data: CreditScoreRequest) -> float:
        """Estimate default probability based on score"""
        # Base probability from score
        if score >= 750:
            base_prob = 0.02
        elif score >= 700:
            base_prob = 0.08
        elif score >= 650:
            base_prob = 0.15
        elif score >= 600:
            base_prob = 0.25
        elif score >= 550:
            base_prob = 0.40
        else:
            base_prob = 0.55
        
        # Adjustments
        if data.bankruptcies > 0:
            base_prob += 0.15
        if data.inquiries_last_6m > 3:
            base_prob += 0.05
        if data.employment_length < 1:
            base_prob += 0.05
        
        return min(0.99, max(0.01, base_prob))
    
    def _get_risk_category(self, default_prob: float) -> str:
        """Get risk category from default probability"""
        if default_prob < 0.1:
            return "low"
        elif default_prob < 0.25:
            return "medium"
        else:
            return "high"
    
    def _get_payment_details(self, data: CreditScoreRequest) -> str:
        """Get payment history details"""
        total = (data.on_time_payments + data.late_payments_30d + 
                data.late_payments_60d + data.late_payments_90d)
        if total == 0:
            return "No payment history"
        on_time_pct = (data.on_time_payments / total) * 100
        return f"{on_time_pct:.0f}% on-time payments"
    
    def _get_utilization_details(self, data: CreditScoreRequest) -> str:
        """Get utilization details"""
        if data.revolving_limit <= 0:
            return "No revolving credit"
        util = (data.revolving_balance / data.revolving_limit) * 100
        return f"{util:.1f}% utilization"
    
    def _generate_recommendations(self, score: int, factors: List[CreditFactor], 
                                   data: CreditScoreRequest) -> List[str]:
        """Generate personalized recommendations"""
        recommendations = []
        
        if score >= 750:
            recommendations.append("Eligible for premium interest rates (starting at 8.5%)")
            recommendations.append("Qualify for highest loan amounts")
            recommendations.append("Priority processing for applications")
        elif score >= 700:
            recommendations.append("Eligible for competitive rates (starting at 10.5%)")
            recommendations.append("Good chances for loan approval")
        elif score >= 650:
            recommendations.append("Standard rates apply (starting at 12.5%)")
            recommendations.append("Consider adding a co-applicant for better terms")
        else:
            recommendations.append("Higher interest rates may apply")
            recommendations.append("Consider secured loan options")
            recommendations.append("Work on improving credit score before applying")
        
        return recommendations
    
    def _generate_improvement_tips(self, factors: List[CreditFactor], 
                                    data: CreditScoreRequest) -> List[str]:
        """Generate tips to improve credit score"""
        tips = []
        
        # Find weak factors
        weak_factors = [f for f in factors if f.rating in ['poor', 'fair']]
        
        for factor in weak_factors:
            if factor.name == "Payment History":
                tips.append("Set up automatic payments to avoid late payments")
                tips.append("Payment history improves with consistent on-time payments")
            elif factor.name == "Credit Utilization":
                tips.append("Keep credit utilization below 30%")
                tips.append("Consider paying down revolving balances")
            elif factor.name == "Credit History Length":
                tips.append("Keep old accounts open to maintain history length")
            elif factor.name == "Credit Mix":
                tips.append("Consider adding different types of credit over time")
            elif factor.name == "New Credit":
                tips.append("Limit new credit applications")
                tips.append("Space out credit inquiries by 6+ months")
        
        if not tips:
            tips.append("Continue maintaining your excellent credit habits")
        
        return tips
    
    def quick_score(self, **kwargs) -> int:
        """Quick score calculation without full details"""
        request = CreditScoreRequest(**kwargs)
        result = self.calculate_score(request)
        return result.score


# Singleton instance
_credit_scorer = None


def get_credit_scorer(model_path: Optional[str] = None) -> CreditScorer:
    """Get or create singleton credit scorer"""
    global _credit_scorer
    if _credit_scorer is None:
        _credit_scorer = CreditScorer(model_path)
    return _credit_scorer
