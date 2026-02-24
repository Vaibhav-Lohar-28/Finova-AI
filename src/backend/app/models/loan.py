"""
Loan Model
Database models for loan applications and management
"""
from sqlalchemy import Column, Integer, String, DateTime, Boolean, Numeric, Text, ForeignKey, Enum
from sqlalchemy.orm import relationship
from datetime import datetime
import enum
from app.database import Base


class LoanStatus(str, enum.Enum):
    """Loan application status enum"""
    DRAFT = "draft"
    SUBMITTED = "submitted"
    DOCUMENT_VERIFICATION = "document_verification"
    CREDIT_CHECK = "credit_check"
    UNDER_REVIEW = "under_review"
    APPROVED = "approved"
    REJECTED = "rejected"
    DISBURSED = "disbursed"
    CLOSED = "closed"
    CANCELLED = "cancelled"


class LoanPurpose(str, enum.Enum):
    """Loan purpose enum"""
    DEBT_CONSOLIDATION = "debt_consolidation"
    CREDIT_CARD = "credit_card"
    HOME_IMPROVEMENT = "home_improvement"
    MAJOR_PURCHASE = "major_purchase"
    SMALL_BUSINESS = "small_business"
    MEDICAL = "medical"
    CAR = "car"
    VACATION = "vacation"
    HOUSE = "house"
    MOVING = "moving"
    RENEWABLE_ENERGY = "renewable_energy"
    WEDDING = "wedding"
    EDUCATION = "education"
    OTHER = "other"


class Loan(Base):
    """
    Loan application model
    
    Stores all loan application details and AI decision data
    """
    __tablename__ = "loans"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    
    # Loan application number (human readable)
    application_number = Column(String(20), unique=True, index=True)
    
    # Loan details
    amount = Column(Numeric(12, 2), nullable=False)
    term_months = Column(Integer, default=36)  # 36, 60 months
    interest_rate = Column(Numeric(5, 2))  # Actual approved rate
    requested_rate = Column(Numeric(5, 2))  # User requested rate
    purpose = Column(String(50))
    purpose_description = Column(Text)
    
    # Status tracking
    status = Column(String(30), default=LoanStatus.DRAFT)
    status_history = Column(Text)  # JSON array of status changes
    
    # Dates
    application_date = Column(DateTime, default=datetime.utcnow)
    submission_date = Column(DateTime)
    decision_date = Column(DateTime)
    disbursement_date = Column(DateTime)
    first_payment_date = Column(DateTime)
    maturity_date = Column(DateTime)
    
    # AI Decision data
    ai_score = Column(Numeric(5, 2))  # Overall AI score (0-100)
    ai_decision = Column(String(20))  # approved, rejected, review
    default_probability = Column(Numeric(5, 4))  # 0.0000 to 1.0000
    risk_category = Column(String(20))  # low, medium, high
    
    # Multi-agent AI data (JSON)
    agent_document_score = Column(Numeric(5, 2))
    agent_credit_score = Column(Numeric(5, 2))
    agent_fraud_score = Column(Numeric(5, 2))
    agent_decision_reasoning = Column(Text)  # JSON
    
    # ML Features snapshot (at time of application)
    ml_features = Column(Text)  # JSON of features used
    
    # Financial calculations
    monthly_emi = Column(Numeric(10, 2))
    total_interest = Column(Numeric(12, 2))
    total_payable = Column(Numeric(12, 2))
    
    # Document verification
    documents_verified = Column(Boolean, default=False)
    documents_verified_at = Column(DateTime)
    documents_verified_by = Column(String(100))
    
    # Admin notes
    admin_notes = Column(Text)
    rejection_reason = Column(String(255))
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    user = relationship("User", back_populates="loans")
    emis = relationship("EMI", back_populates="loan", cascade="all, delete-orphan")
    documents = relationship("LoanDocument", back_populates="loan", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<Loan(id={self.id}, app_num={self.application_number}, status={self.status})>"
    
    def generate_application_number(self):
        """Generate unique application number"""
        timestamp = datetime.utcnow().strftime("%Y%m%d")
        random_suffix = str(self.id).zfill(4)
        return f"FNV{timestamp}{random_suffix}"


class LoanDocument(Base):
    """
    Loan document model
    Stores uploaded documents for KYC and verification
    """
    __tablename__ = "loan_documents"
    
    id = Column(Integer, primary_key=True, index=True)
    loan_id = Column(Integer, ForeignKey("loans.id"), nullable=False)
    
    document_type = Column(String(50))  # pan_card, aadhar, salary_slip, bank_statement, etc.
    document_name = Column(String(255))
    file_path = Column(String(500))  # S3 or local path
    file_size = Column(Integer)  # bytes
    mime_type = Column(String(100))
    
    # Verification
    is_verified = Column(Boolean, default=False)
    verification_status = Column(String(20), default="pending")  # pending, verified, rejected
    verification_notes = Column(Text)
    extracted_data = Column(Text)  # JSON of OCR extracted data
    
    uploaded_at = Column(DateTime, default=datetime.utcnow)
    verified_at = Column(DateTime)
    
    loan = relationship("Loan", back_populates="documents")
    
    def __repr__(self):
        return f"<LoanDocument(id={self.id}, type={self.document_type}, verified={self.is_verified})>"


class EMI(Base):
    """
    EMI (Equated Monthly Installment) model
    Tracks loan repayment schedule
    """
    __tablename__ = "emis"
    
    id = Column(Integer, primary_key=True, index=True)
    loan_id = Column(Integer, ForeignKey("loans.id"), nullable=False)
    
    # EMI details
    emi_number = Column(Integer, nullable=False)  # 1, 2, 3...
    due_date = Column(DateTime, nullable=False)
    
    # Amount breakdown
    amount = Column(Numeric(10, 2), nullable=False)  # Total EMI amount
    principal = Column(Numeric(10, 2), nullable=False)
    interest = Column(Numeric(10, 2), nullable=False)
    
    # Payment tracking
    status = Column(String(20), default="pending")  # pending, paid, overdue, partial
    
    # Payment details
    paid_date = Column(DateTime)
    paid_amount = Column(Numeric(10, 2))
    payment_mode = Column(String(50))  # bank_transfer, upi, cheque, cash
    payment_reference = Column(String(100))  # Transaction ID
    
    # Late payment
    penalty_amount = Column(Numeric(10, 2), default=0)
    days_overdue = Column(Integer, default=0)
    
    # Notifications
    reminder_sent = Column(Boolean, default=False)
    reminder_sent_at = Column(DateTime)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    loan = relationship("Loan", back_populates="emis")
    
    def __repr__(self):
        return f"<EMI(id={self.id}, loan_id={self.loan_id}, emi_num={self.emi_number}, status={self.status})>"
    
    def calculate_penalty(self, daily_rate: float = 0.001):
        """Calculate late payment penalty"""
        if self.days_overdue > 0:
            self.penalty_amount = float(self.amount) * daily_rate * self.days_overdue
        return self.penalty_amount


class LoanPayment(Base):
    """
    Individual payment records
    Tracks all payments made towards loans
    """
    __tablename__ = "loan_payments"
    
    id = Column(Integer, primary_key=True, index=True)
    loan_id = Column(Integer, ForeignKey("loans.id"), nullable=False)
    emi_id = Column(Integer, ForeignKey("emis.id"), nullable=True)
    
    amount = Column(Numeric(10, 2), nullable=False)
    payment_date = Column(DateTime, default=datetime.utcnow)
    payment_mode = Column(String(50))
    payment_reference = Column(String(100))
    status = Column(String(20), default="completed")  # completed, pending, failed
    
    # Metadata
    ip_address = Column(String(45))
    user_agent = Column(Text)
    notes = Column(Text)
    
    created_at = Column(DateTime, default=datetime.utcnow)
