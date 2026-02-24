"""
EMI Management API Endpoints

Handles:
- EMI payment processing
- Payment history
- Overdue management
- EMI analytics
- Penalty waiver (admin)
"""
from fastapi import APIRouter, Depends, HTTPException, status, BackgroundTasks
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime
from decimal import Decimal
import logging

from app.database import get_db
from app.models.user import User
from app.models.loan import Loan, EMI, LoanPayment, LoanStatus
from app.api.v1.auth import get_current_user, get_current_admin_user
from app.services.emi_automation import EMIAutomationService, get_emi_automation_service
from app.schemas.emi import (
    EMIPaymentRequest, EMIPaymentResponse,
    EMIResponse, EMIDetailResponse,
    EMIAnalyticsResponse, UpcomingEMIResponse,
    OverdueEMIResponse, PenaltyWaiverRequest,
    PaymentHistoryResponse, AutoDebitResponse
)

logger = logging.getLogger(__name__)
router = APIRouter()


# ============================================================================
# EMI Payment Endpoints
# ============================================================================

@router.post("/pay", response_model=EMIPaymentResponse)
async def pay_emi(
    request: EMIPaymentRequest,
    background_tasks: BackgroundTasks,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Pay an EMI manually
    
    - Supports multiple payment modes: upi, bank_transfer, card, etc.
    - Processes payment and updates EMI status
    - Sends confirmation notification
    """
    # Verify EMI exists and belongs to user
    emi = db.query(EMI).join(Loan).filter(
        EMI.id == request.emi_id,
        Loan.user_id == current_user.id
    ).first()
    
    if not emi:
        raise HTTPException(status_code=404, detail="EMI not found")
    
    if emi.status == "paid":
        raise HTTPException(status_code=400, detail="EMI already paid")
    
    # Calculate total due
    total_due = float(emi.amount + emi.penalty_amount)
    
    if request.amount < float(emi.amount):
        raise HTTPException(
            status_code=400, 
            detail=f"Minimum payment amount is ₹{emi.amount}"
        )
    
    # Process payment
    service = get_emi_automation_service(db)
    
    try:
        updated_emi, payment, result = service.process_payment(
            emi_id=request.emi_id,
            amount=request.amount,
            payment_mode=request.payment_mode,
            payment_reference=request.payment_reference or f"MANUAL{datetime.utcnow().strftime('%Y%m%d%H%M%S')}",
            paid_date=datetime.utcnow(),
            ip_address=request.ip_address,
            user_agent=request.user_agent
        )
        
        return EMIPaymentResponse(
            success=True,
            message="Payment processed successfully",
            emi_id=updated_emi.id,
            payment_id=payment.id,
            amount_paid=request.amount,
            penalty_paid=float(updated_emi.penalty_amount) if request.amount >= total_due else 0,
            balance_remaining=result["balance_remaining"],
            status=updated_emi.status,
            transaction_id=payment.payment_reference,
            paid_at=payment.payment_date
        )
        
    except Exception as e:
        logger.error(f"Payment failed: {e}")
        raise HTTPException(status_code=500, detail=f"Payment processing failed: {str(e)}")


@router.post("/{emi_id}/auto-debit", response_model=AutoDebitResponse)
async def trigger_auto_debit(
    emi_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Trigger auto-debit for an EMI (simulated)
    
    Attempts to auto-debit the EMI amount from user's account.
    95% success rate in simulation.
    """
    # Verify EMI
    emi = db.query(EMI).join(Loan).filter(
        EMI.id == emi_id,
        Loan.user_id == current_user.id
    ).first()
    
    if not emi:
        raise HTTPException(status_code=404, detail="EMI not found")
    
    if emi.status == "paid":
        raise HTTPException(status_code=400, detail="EMI already paid")
    
    service = get_emi_automation_service(db)
    success, payment = service.process_auto_debit(emi_id)
    
    if success and payment:
        return AutoDebitResponse(
            success=True,
            message="Auto-debit successful",
            emi_id=emi_id,
            amount_debited=float(emi.amount + emi.penalty_amount),
            transaction_id=payment.payment_reference,
            paid_at=payment.payment_date
        )
    else:
        return AutoDebitResponse(
            success=False,
            message="Auto-debit failed. Please make manual payment.",
            emi_id=emi_id
        )


# ============================================================================
# EMI Query Endpoints
# ============================================================================

@router.get("/my-emis", response_model=List[UpcomingEMIResponse])
async def get_my_emis(
    status: Optional[str] = None,
    upcoming_days: int = 90,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get all EMIs for current user
    
    - Filter by status: pending, paid, overdue, partial
    - Get upcoming EMIs within specified days
    """
    query = db.query(EMI).join(Loan).filter(Loan.user_id == current_user.id)
    
    if status:
        query = query.filter(EMI.status == status)
    else:
        # Default: pending and overdue
        query = query.filter(EMI.status.in_(["pending", "overdue", "partial"]))
    
    emis = query.order_by(EMI.due_date).all()
    
    return [
        UpcomingEMIResponse(
            id=emi.id,
            loan_id=emi.loan_id,
            loan_number=emi.loan.application_number if emi.loan else None,
            emi_number=emi.emi_number,
            due_date=emi.due_date,
            amount=float(emi.amount),
            principal=float(emi.principal),
            interest=float(emi.interest),
            penalty_amount=float(emi.penalty_amount),
            total_due=float(emi.amount + emi.penalty_amount),
            status=emi.status,
            days_overdue=emi.days_overdue
        )
        for emi in emis
    ]


@router.get("/overdue", response_model=List[OverdueEMIResponse])
async def get_overdue_emis(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get all overdue EMIs for current user
    """
    service = get_emi_automation_service(db)
    overdue_emis = service.get_overdue_emis(current_user.id)
    
    return [
        OverdueEMIResponse(
            id=emi.id,
            loan_id=emi.loan_id,
            loan_number=emi.loan.application_number if emi.loan else None,
            emi_number=emi.emi_number,
            due_date=emi.due_date,
            amount=float(emi.amount),
            penalty_amount=float(emi.penalty_amount),
            total_due=float(emi.amount + emi.penalty_amount),
            days_overdue=emi.days_overdue,
            status=emi.status
        )
        for emi in overdue_emis
    ]


@router.get("/{emi_id}", response_model=EMIDetailResponse)
async def get_emi_details(
    emi_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get detailed EMI information including payment history
    """
    emi = db.query(EMI).join(Loan).filter(
        EMI.id == emi_id,
        Loan.user_id == current_user.id
    ).first()
    
    if not emi:
        raise HTTPException(status_code=404, detail="EMI not found")
    
    # Get payment history
    payments = db.query(LoanPayment).filter(LoanPayment.emi_id == emi_id).all()
    
    return EMIDetailResponse(
        id=emi.id,
        loan_id=emi.loan_id,
        loan_number=emi.loan.application_number if emi.loan else None,
        emi_number=emi.emi_number,
        due_date=emi.due_date,
        amount=float(emi.amount),
        principal=float(emi.principal),
        interest=float(emi.interest),
        penalty_amount=float(emi.penalty_amount),
        total_due=float(emi.amount + emi.penalty_amount),
        status=emi.status,
        paid_date=emi.paid_date,
        paid_amount=float(emi.paid_amount) if emi.paid_amount else None,
        payment_mode=emi.payment_mode,
        payment_reference=emi.payment_reference,
        days_overdue=emi.days_overdue,
        payments=[
            PaymentHistoryResponse(
                id=p.id,
                amount=float(p.amount),
                payment_date=p.payment_date,
                payment_mode=p.payment_mode,
                payment_reference=p.payment_reference,
                status=p.status
            )
            for p in payments
        ]
    )


# ============================================================================
# Analytics Endpoints
# ============================================================================

@router.get("/analytics/summary", response_model=EMIAnalyticsResponse)
async def get_emi_analytics(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get EMI analytics for current user
    
    Returns:
    - Total paid/pending amounts
    - Overdue statistics
    - Status distribution
    """
    service = get_emi_automation_service(db)
    analytics = service.get_emi_analytics(current_user.id)
    
    # Calculate next due EMI
    upcoming = service.get_upcoming_emis(current_user.id, days=30)
    next_emi = upcoming[0] if upcoming else None
    
    return EMIAnalyticsResponse(
        total_paid=analytics["total_paid"],
        total_pending=analytics["total_pending"],
        total_penalty=analytics["total_penalty"],
        overdue_count=analytics["overdue"]["count"],
        overdue_amount=analytics["overdue"]["amount"],
        status_distribution=analytics["status_distribution"],
        next_due_emi={
            "id": next_emi.id,
            "due_date": next_emi.due_date,
            "amount": float(next_emi.amount)
        } if next_emi else None
    )


# ============================================================================
# Admin Endpoints
# ============================================================================

@router.get("/admin/all-overdue", response_model=List[OverdueEMIResponse])
async def get_all_overdue_emis(
    min_days: int = 1,
    current_user: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db)
):
    """
    Get all overdue EMIs (Admin only)
    
    Useful for collection team.
    """
    service = get_emi_automation_service(db)
    overdue_emis = service.get_overdue_emis()
    
    # Filter by minimum days overdue
    overdue_emis = [e for e in overdue_emis if e.days_overdue >= min_days]
    
    return [
        OverdueEMIResponse(
            id=emi.id,
            loan_id=emi.loan_id,
            loan_number=emi.loan.application_number if emi.loan else None,
            user_id=emi.loan.user_id if emi.loan else None,
            user_name=emi.loan.user.full_name if emi.loan and emi.loan.user else None,
            user_phone=emi.loan.user.phone if emi.loan and emi.loan.user else None,
            emi_number=emi.emi_number,
            due_date=emi.due_date,
            amount=float(emi.amount),
            penalty_amount=float(emi.penalty_amount),
            total_due=float(emi.amount + emi.penalty_amount),
            days_overdue=emi.days_overdue,
            status=emi.status
        )
        for emi in overdue_emis
    ]


@router.post("/admin/{emi_id}/waive-penalty")
async def waive_penalty(
    emi_id: int,
    request: PenaltyWaiverRequest,
    current_user: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db)
):
    """
    Waive penalty for an EMI (Admin only)
    
    Requires reason for audit trail.
    """
    service = get_emi_automation_service(db)
    
    try:
        emi = service.waive_penalty(
            emi_id=emi_id,
            waived_by=current_user.email,
            reason=request.reason
        )
        
        return {
            "success": True,
            "message": f"Penalty of ₹{request.penalty_amount} waived successfully",
            "emi_id": emi.id,
            "waived_by": current_user.email,
            "reason": request.reason
        }
        
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/admin/update-overdue-status")
async def update_overdue_status(
    background_tasks: BackgroundTasks,
    current_user: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db)
):
    """
    Manually trigger overdue status update (Admin only)
    
    This is usually run as a scheduled task, but can be triggered manually.
    """
    service = get_emi_automation_service(db)
    stats = service.update_overdue_status()
    
    return {
        "success": True,
        "message": "Overdue status updated",
        "statistics": stats
    }


@router.post("/admin/send-reminders")
async def send_payment_reminders(
    background_tasks: BackgroundTasks,
    current_user: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db)
):
    """
    Manually trigger payment reminders (Admin only)
    
    Sends reminders based on the schedule (7, 3, 1 days before and after due date).
    """
    service = get_emi_automation_service(db)
    stats = service.send_payment_reminders()
    
    return {
        "success": True,
        "message": "Payment reminders sent",
        "statistics": stats
    }


@router.get("/admin/analytics/dashboard")
async def get_admin_dashboard_analytics(
    current_user: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db)
):
    """
    Get comprehensive EMI analytics for admin dashboard
    """
    service = get_emi_automation_service(db)
    analytics = service.get_emi_analytics()
    
    # Additional admin metrics
    today = datetime.utcnow()
    
    # Today's collections
    today_collections = db.query(LoanPayment).filter(
        func.date(LoanPayment.payment_date) == today.date()
    ).all()
    
    today_amount = sum(float(p.amount) for p in today_collections)
    
    # Month-to-date collections
    month_start = today.replace(day=1)
    mtd_collections = db.query(LoanPayment).filter(
        LoanPayment.payment_date >= month_start
    ).all()
    
    mtd_amount = sum(float(p.amount) for p in mtd_collections)
    
    return {
        "overall": analytics,
        "today": {
            "payments_count": len(today_collections),
            "amount_collected": today_amount
        },
        "month_to_date": {
            "payments_count": len(mtd_collections),
            "amount_collected": mtd_amount
        }
    }
