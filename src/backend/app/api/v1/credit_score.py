"""
Credit Score & Customer Segmentation API Endpoints

Endpoints for:
- Calculating credit scores
- Viewing credit score history
- Customer segmentation
- Segment analytics
"""
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import List, Optional
from datetime import datetime, timedelta
import logging

from app.database import get_db
from app.models.user import User
from app.models.loan import Loan, LoanStatus
from app.models.credit_score import CreditScore, UserSegment, CreditScoreHistory
from app.api.v1.auth import get_current_user, get_current_admin_user
from app.ml.credit_scoring import (
    get_credit_scorer, 
    get_segmentation,
    CreditScoreRequest,
    CreditScoreResult,
    SegmentationFeatures
)
from app.schemas.credit_score import (
    CreditScoreResponse,
    CreditScoreHistoryResponse,
    CalculateCreditScoreRequest,
    CustomerSegmentResponse,
    SegmentAnalyticsResponse,
    ImprovementTipsResponse
)

logger = logging.getLogger(__name__)
router = APIRouter()


# ============================================================================
# Helper Functions
# ============================================================================

def _prepare_credit_features(user: User, loans: List[Loan]) -> dict:
    """Prepare features for credit score calculation from user data"""
    
    # Calculate payment history
    total_emis = 0
    on_time_payments = 0
    late_payments_30d = 0
    late_payments_60d = 0
    late_payments_90d = 0
    
    for loan in loans:
        if loan.status in [LoanStatus.APPROVED, LoanStatus.DISBURSED, LoanStatus.CLOSED]:
            for emi in loan.emis:
                total_emis += 1
                if emi.status == "paid":
                    if emi.paid_date and emi.due_date:
                        days_diff = (emi.paid_date - emi.due_date).days
                        if days_diff <= 0:
                            on_time_payments += 1
                        elif days_diff <= 30:
                            late_payments_30d += 1
                        elif days_diff <= 60:
                            late_payments_60d += 1
                        else:
                            late_payments_90d += 1
                    else:
                        on_time_payments += 1
    
    # Calculate credit utilization (if we have credit card data)
    # For now, estimate based on loan burden
    total_loan_amount = sum(float(loan.amount) for loan in loans if loan.status == LoanStatus.APPROVED)
    annual_income = float(user.annual_income) if user.annual_income else 500000
    
    # Estimate revolving utilization based on debt-to-income
    dti = (total_loan_amount * 0.05 * 12) / max(annual_income, 1)
    estimated_utilization = min(dti * 100, 100)
    
    return {
        "annual_income": annual_income,
        "employment_length": user.employment_length or 0,
        "fico_score": user.credit_score,
        "total_accounts": len(loans) + 2,  # Loans + some assumed accounts
        "open_accounts": len([l for l in loans if l.status == LoanStatus.APPROVED]),
        "on_time_payments": on_time_payments,
        "late_payments_30d": late_payments_30d,
        "late_payments_60d": late_payments_60d,
        "late_payments_90d": late_payments_90d,
        "revolving_balance": total_loan_amount * 0.3,
        "revolving_limit": max(total_loan_amount * 2, 100000),
        "total_loan_amount": total_loan_amount,
        "active_loans": len([l for l in loans if l.status == LoanStatus.APPROVED]),
        "delinquencies_2yrs": late_payments_30d + late_payments_60d + late_payments_90d,
        "bankruptcies": 0,
        "public_records": 0,
        "inquiries_last_6m": 0,
        "home_ownership": "RENT",
        "mortgage_accounts": 0,
        "existing_customer": True,
        "previous_loans_paid": len([l for l in loans if l.status == LoanStatus.CLOSED])
    }


def _save_credit_score(db: Session, user_id: int, result: CreditScoreResult, 
                       input_features: dict) -> CreditScore:
    """Save credit score result to database"""
    
    # Extract factor scores
    factor_map = {f.name: f for f in result.factors}
    
    credit_score = CreditScore(
        user_id=user_id,
        score=result.score,
        range_category=result.range.value,
        rating=result.rating,
        default_probability=result.default_probability,
        risk_category=result.risk_category,
        
        # Factor scores
        payment_history_score=factor_map.get('Payment History', {}).score_contribution if 'Payment History' in factor_map else None,
        payment_history_rating=factor_map.get('Payment History', {}).rating if 'Payment History' in factor_map else None,
        
        credit_utilization_score=factor_map.get('Credit Utilization', {}).score_contribution if 'Credit Utilization' in factor_map else None,
        credit_utilization_rating=factor_map.get('Credit Utilization', {}).rating if 'Credit Utilization' in factor_map else None,
        
        credit_history_score=factor_map.get('Credit History Length', {}).score_contribution if 'Credit History Length' in factor_map else None,
        credit_history_rating=factor_map.get('Credit History Length', {}).rating if 'Credit History Length' in factor_map else None,
        
        credit_mix_score=factor_map.get('Credit Mix', {}).score_contribution if 'Credit Mix' in factor_map else None,
        credit_mix_rating=factor_map.get('Credit Mix', {}).rating if 'Credit Mix' in factor_map else None,
        
        new_credit_score=factor_map.get('New Credit', {}).score_contribution if 'New Credit' in factor_map else None,
        new_credit_rating=factor_map.get('New Credit', {}).rating if 'New Credit' in factor_map else None,
        
        factors_detail=[f.dict() for f in result.factors],
        recommendations=result.recommendations,
        improvement_tips=result.improvement_tips,
        input_features=input_features,
        model_version=result.model_version,
        expires_at=datetime.utcnow() + timedelta(days=30)
    )
    
    db.add(credit_score)
    db.commit()
    db.refresh(credit_score)
    
    # Update user's current credit score
    user = db.query(User).filter(User.id == user_id).first()
    if user:
        user.credit_score = result.score
        user.credit_rating = result.range.value
        db.commit()
    
    return credit_score


def _save_segment(db: Session, user_id: int, segment_result, features: dict) -> UserSegment:
    """Save segmentation result to database"""
    
    user_segment = UserSegment(
        user_id=user_id,
        segment=segment_result.segment.value,
        segment_name=segment_result.segment_name,
        cluster_id=segment_result.cluster_id,
        cluster_confidence=segment_result.cluster_confidence,
        features_snapshot=features,
        vs_segment_avg=segment_result.vs_segment_avg,
        lifetime_value_estimate=segment_result.lifetime_value_estimate,
        churn_risk=segment_result.churn_risk,
        model_version="1.0.0"
    )
    
    db.add(user_segment)
    db.commit()
    db.refresh(user_segment)
    
    return user_segment


# ============================================================================
# Credit Score Endpoints
# ============================================================================

@router.post("/calculate", response_model=CreditScoreResponse)
async def calculate_credit_score(
    request: CalculateCreditScoreRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Calculate credit score for the current user
    
    - Uses user's loan history and profile
    - Returns detailed score breakdown
    - Saves result to database
    """
    # Get user's loans
    loans = db.query(Loan).filter(Loan.user_id == current_user.id).all()
    
    # Prepare features
    if request.manual_features:
        features = request.manual_features.dict()
    else:
        features = _prepare_credit_features(current_user, loans)
    
    # Calculate score
    scorer = get_credit_scorer()
    credit_request = CreditScoreRequest(**features)
    result = scorer.calculate_score(credit_request)
    
    # Save to database
    credit_score = _save_credit_score(db, current_user.id, result, features)
    
    logger.info(f"Credit score calculated for user {current_user.id}: {result.score}")
    
    return CreditScoreResponse(
        id=credit_score.id,
        score=result.score,
        range=result.range.value,
        rating=result.rating,
        default_probability=result.default_probability,
        risk_category=result.risk_category,
        factors=result.factors,
        recommendations=result.recommendations,
        improvement_tips=result.improvement_tips,
        calculated_at=result.calculated_at,
        expires_at=credit_score.expires_at
    )


@router.get("/my-score", response_model=CreditScoreResponse)
async def get_my_credit_score(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get current user's latest credit score
    
    Returns the most recent calculated credit score.
    If no score exists or expired, returns 404 with message to calculate first.
    """
    # Get latest score
    latest_score = db.query(CreditScore).filter(
        CreditScore.user_id == current_user.id
    ).order_by(CreditScore.calculated_at.desc()).first()
    
    if not latest_score:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No credit score found. Please calculate your score first using POST /credit-score/calculate"
        )
    
    # Check if expired
    is_expired = latest_score.expires_at and latest_score.expires_at < datetime.utcnow()
    
    return CreditScoreResponse(
        id=latest_score.id,
        score=latest_score.score,
        range=latest_score.range_category,
        rating=latest_score.rating,
        default_probability=float(latest_score.default_probability) if latest_score.default_probability else None,
        risk_category=latest_score.risk_category,
        factors=latest_score.factors_detail,
        recommendations=latest_score.recommendations,
        improvement_tips=latest_score.improvement_tips,
        calculated_at=latest_score.calculated_at,
        expires_at=latest_score.expires_at,
        is_expired=is_expired
    )


@router.get("/history", response_model=List[CreditScoreHistoryResponse])
async def get_credit_score_history(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
    limit: int = Query(12, ge=1, le=100)
):
    """
    Get credit score history over time
    
    Returns historical credit scores for trend analysis.
    Default returns last 12 scores.
    """
    scores = db.query(CreditScore).filter(
        CreditScore.user_id == current_user.id
    ).order_by(CreditScore.calculated_at.desc()).limit(limit).all()
    
    return [
        CreditScoreHistoryResponse(
            id=s.id,
            score=s.score,
            range=s.range_category,
            rating=s.rating,
            risk_category=s.risk_category,
            calculated_at=s.calculated_at
        )
        for s in reversed(scores)  # Oldest first
    ]


@router.get("/improvement-tips", response_model=ImprovementTipsResponse)
async def get_improvement_tips(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get personalized credit improvement tips
    
    Based on user's latest credit score and weak factors.
    """
    latest_score = db.query(CreditScore).filter(
        CreditScore.user_id == current_user.id
    ).order_by(CreditScore.calculated_at.desc()).first()
    
    if not latest_score:
        # Return generic tips
        return ImprovementTipsResponse(
            current_score=None,
            target_score=750,
            tips=[
                "Pay all bills on time",
                "Keep credit utilization below 30%",
                "Don't close old credit accounts",
                "Limit new credit applications",
                "Monitor your credit report regularly"
            ],
            potential_improvement="+50-100 points in 6 months"
        )
    
    return ImprovementTipsResponse(
        current_score=latest_score.score,
        target_score=min(850, latest_score.score + 50),
        tips=latest_score.improvement_tips or [],
        potential_improvement=f"+{max(10, 750 - latest_score.score)} points with consistent effort"
    )


# ============================================================================
# Customer Segmentation Endpoints
# ============================================================================

@router.post("/segment", response_model=CustomerSegmentResponse)
async def segment_customer(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Segment current user into a customer category
    
    Uses K-means clustering to assign customer segment:
    - VIP: High value, excellent credit
    - Premium: Good value, good credit
    - Standard: Average customers
    - Growing: New/potential growth
    - High Risk: Need monitoring
    - At Risk: Financial distress
    """
    # Get user's data
    loans = db.query(Loan).filter(Loan.user_id == current_user.id).all()
    latest_credit = db.query(CreditScore).filter(
        CreditScore.user_id == current_user.id
    ).order_by(CreditScore.calculated_at.desc()).first()
    
    credit_score = latest_credit.score if latest_credit else (current_user.credit_score or 650)
    
    # Prepare features for segmentation
    features = {
        "credit_score": credit_score,
        "annual_income": float(current_user.annual_income) if current_user.annual_income else 500000,
        "total_loan_amount": sum(float(loan.amount) for loan in loans if loan.status == LoanStatus.APPROVED),
        "active_loans": len([l for l in loans if l.status == LoanStatus.APPROVED]),
        "payment_consistency": 0.9 if latest_credit and latest_credit.score > 700 else 0.7,
        "credit_utilization": 0.3,
        "account_age_months": max(12, (datetime.utcnow() - current_user.created_at).days // 30) if current_user.created_at else 12,
        "transaction_frequency": 10,
        "avg_transaction_amount": 5000,
        "digital_engagement_score": 0.6
    }
    
    # Segment customer
    segmentation = get_segmentation()
    result = segmentation.segment_customer(features, str(current_user.id))
    
    # Save segment
    user_segment = _save_segment(db, current_user.id, result, features)
    
    # Get segment profile
    profile = segmentation.get_segment_profile(result.segment)
    
    return CustomerSegmentResponse(
        segment=result.segment.value,
        segment_name=result.segment_name,
        description=profile.description,
        cluster_confidence=result.cluster_confidence,
        lifetime_value_estimate=result.lifetime_value_estimate,
        churn_risk=result.churn_risk,
        recommended_products=profile.recommended_products,
        interest_rate_range=profile.interest_rate_range,
        max_loan_multiplier=profile.max_loan_multiplier,
        marketing_strategy=profile.marketing_strategy,
        segmented_at=result.segmented_at
    )


@router.get("/my-segment", response_model=CustomerSegmentResponse)
async def get_my_segment(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get current user's segment
    """
    latest_segment = db.query(UserSegment).filter(
        UserSegment.user_id == current_user.id
    ).order_by(UserSegment.segmented_at.desc()).first()
    
    if not latest_segment:
        # Auto-segment
        return await segment_customer(current_user, db)
    
    # Get profile
    segmentation = get_segmentation()
    from app.ml.credit_scoring.models import CustomerSegment
    profile = segmentation.get_segment_profile(
        CustomerSegment(latest_segment.segment)
    )
    
    return CustomerSegmentResponse(
        segment=latest_segment.segment,
        segment_name=latest_segment.segment_name,
        description=profile.description,
        cluster_confidence=float(latest_segment.cluster_confidence) if latest_segment.cluster_confidence else None,
        lifetime_value_estimate=float(latest_segment.lifetime_value_estimate) if latest_segment.lifetime_value_estimate else None,
        churn_risk=latest_segment.churn_risk,
        recommended_products=profile.recommended_products,
        interest_rate_range=profile.interest_rate_range,
        max_loan_multiplier=profile.max_loan_multiplier,
        marketing_strategy=profile.marketing_strategy,
        segmented_at=latest_segment.segmented_at
    )


# ============================================================================
# Admin Analytics Endpoints
# ============================================================================

@router.get("/admin/analytics", response_model=SegmentAnalyticsResponse)
async def get_segment_analytics(
    current_user: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db)
):
    """
    Get segment analytics (Admin only)
    
    Returns distribution and metrics for all customer segments.
    """
    # Get segment distribution
    segment_counts = db.query(
        UserSegment.segment,
        func.count(UserSegment.id).label('count')
    ).group_by(UserSegment.segment).all()
    
    distribution = {s.segment: s.count for s in segment_counts}
    
    # Get average credit scores by segment
    segment_scores = db.query(
        UserSegment.segment,
        func.avg(CreditScore.score).label('avg_score')
    ).join(CreditScore, CreditScore.user_id == UserSegment.user_id).group_by(UserSegment.segment).all()
    
    avg_scores = {s.segment: round(s.avg_score, 1) for s in segment_scores}
    
    return SegmentAnalyticsResponse(
        total_segmented=sum(distribution.values()),
        segment_distribution=distribution,
        average_credit_scores=avg_scores,
        generated_at=datetime.utcnow()
    )


@router.get("/admin/user/{user_id}/score", response_model=CreditScoreResponse)
async def get_user_credit_score_admin(
    user_id: int,
    current_user: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db)
):
    """
    Get any user's credit score (Admin only)
    """
    latest_score = db.query(CreditScore).filter(
        CreditScore.user_id == user_id
    ).order_by(CreditScore.calculated_at.desc()).first()
    
    if not latest_score:
        raise HTTPException(status_code=404, detail="No credit score found for this user")
    
    return CreditScoreResponse(
        id=latest_score.id,
        score=latest_score.score,
        range=latest_score.range_category,
        rating=latest_score.rating,
        default_probability=float(latest_score.default_probability) if latest_score.default_probability else None,
        risk_category=latest_score.risk_category,
        factors=latest_score.factors_detail,
        recommendations=latest_score.recommendations,
        improvement_tips=latest_score.improvement_tips,
        calculated_at=latest_score.calculated_at,
        expires_at=latest_score.expires_at
    )
