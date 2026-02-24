"""
Database Models
All SQLAlchemy models are imported here
"""
from app.models.user import User, UserSession
from app.models.loan import Loan, LoanDocument, EMI, LoanPayment, LoanStatus, LoanPurpose
from app.models.credit_score import (
    CreditScore, 
    UserSegment,
    CreditScoreHistory
)

__all__ = [
    "User",
    "UserSession",
    "Loan",
    "LoanDocument",
    "EMI",
    "LoanPayment",
    "LoanStatus",
    "LoanPurpose",
    "CreditScore",
    "UserSegment",
    "CreditScoreHistory",
]
