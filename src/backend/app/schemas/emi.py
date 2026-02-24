"""
EMI Management Schemas
Pydantic models for EMI API requests and responses
"""
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime


# ============================================================================
# Payment Schemas
# ============================================================================

class EMIPaymentRequest(BaseModel):
    """EMI payment request"""
    emi_id: int
    amount: float = Field(..., gt=0, description="Payment amount")
    payment_mode: str = Field(..., description="upi, bank_transfer, card, net_banking, cash")
    payment_reference: Optional[str] = Field(None, description="Transaction reference number")
    ip_address: Optional[str] = None
    user_agent: Optional[str] = None


class EMIPaymentResponse(BaseModel):
    """EMI payment response"""
    success: bool
    message: str
    emi_id: int
    payment_id: int
    amount_paid: float
    penalty_paid: float
    balance_remaining: float
    status: str
    transaction_id: str
    paid_at: datetime


class AutoDebitResponse(BaseModel):
    """Auto-debit response"""
    success: bool
    message: str
    emi_id: int
    amount_debited: Optional[float] = None
    transaction_id: Optional[str] = None
    paid_at: Optional[datetime] = None


# ============================================================================
# EMI Detail Schemas
# ============================================================================

class PaymentHistoryResponse(BaseModel):
    """Payment history entry"""
    id: int
    amount: float
    payment_date: datetime
    payment_mode: Optional[str]
    payment_reference: Optional[str]
    status: str


class EMIResponse(BaseModel):
    """Basic EMI response"""
    id: int
    loan_id: int
    emi_number: int
    due_date: datetime
    amount: float
    principal: float
    interest: float
    status: str
    paid_date: Optional[datetime] = None
    paid_amount: Optional[float] = None


class UpcomingEMIResponse(BaseModel):
    """Upcoming EMI response"""
    id: int
    loan_id: int
    loan_number: Optional[str]
    emi_number: int
    due_date: datetime
    amount: float
    principal: float
    interest: float
    penalty_amount: float
    total_due: float
    status: str
    days_overdue: int


class OverdueEMIResponse(BaseModel):
    """Overdue EMI response"""
    id: int
    loan_id: int
    loan_number: Optional[str]
    user_id: Optional[int] = None
    user_name: Optional[str] = None
    user_phone: Optional[str] = None
    emi_number: int
    due_date: datetime
    amount: float
    penalty_amount: float
    total_due: float
    days_overdue: int
    status: str


class EMIDetailResponse(BaseModel):
    """Detailed EMI response with payment history"""
    id: int
    loan_id: int
    loan_number: Optional[str]
    emi_number: int
    due_date: datetime
    amount: float
    principal: float
    interest: float
    penalty_amount: float
    total_due: float
    status: str
    paid_date: Optional[datetime] = None
    paid_amount: Optional[float] = None
    payment_mode: Optional[str] = None
    payment_reference: Optional[str] = None
    days_overdue: int
    payments: List[PaymentHistoryResponse]


# ============================================================================
# Analytics Schemas
# ============================================================================

class NextDueEMI(BaseModel):
    """Next due EMI info"""
    id: int
    due_date: datetime
    amount: float


class EMIAnalyticsResponse(BaseModel):
    """EMI analytics response"""
    total_paid: float
    total_pending: float
    total_penalty: float
    overdue_count: int
    overdue_amount: float
    status_distribution: Dict[str, int]
    next_due_emi: Optional[NextDueEMI] = None


# ============================================================================
# Admin Schemas
# ============================================================================

class PenaltyWaiverRequest(BaseModel):
    """Penalty waiver request (Admin only)"""
    penalty_amount: float
    reason: str = Field(..., min_length=10, description="Reason for waiver (audit trail)")


class BulkReminderRequest(BaseModel):
    """Bulk reminder request"""
    emi_ids: Optional[List[int]] = None  # None = all pending
    reminder_type: str = Field(..., description="upcoming, overdue, or both")


class EMIModificationRequest(BaseModel):
    """EMI modification request (Admin only)"""
    new_due_date: Optional[datetime] = None
    new_amount: Optional[float] = None
    reason: str
