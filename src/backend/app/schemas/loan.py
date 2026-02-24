"""
Loan Schemas
Pydantic models for loan requests and responses
"""
from pydantic import BaseModel, Field, validator
from typing import Optional, List
from datetime import datetime
from decimal import Decimal


class LoanCreate(BaseModel):
    """Schema for creating a new loan application"""
    amount: float = Field(..., gt=0, description="Loan amount requested")
    term_months: int = Field(default=36, ge=12, le=60, description="Loan term")
    purpose: str = Field(..., description="Purpose of loan")
    purpose_description: Optional[str] = Field(None, description="Detailed description")
    
    # Financial info
    annual_income: float = Field(..., gt=0, description="Annual income")
    employment_type: str = Field(..., description="salaried/self-employed/business")
    employment_length: int = Field(default=0, ge=0, description="Years at current job")
    company_name: Optional[str] = None
    
    # Credit info
    fico_score: Optional[int] = Field(None, ge=300, le=850)
    dti: Optional[float] = Field(None, ge=0, le=100, description="Debt-to-income ratio")
    
    # Address
    address_line1: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    zip_code: Optional[str] = None


class LoanResponse(BaseModel):
    """Schema for loan response"""
    id: int
    application_number: Optional[str]
    amount: Decimal
    term_months: int
    interest_rate: Optional[Decimal]
    purpose: str
    status: str
    
    # AI Decision
    ai_score: Optional[Decimal]
    ai_decision: Optional[str]
    default_probability: Optional[Decimal]
    risk_category: Optional[str]
    
    # Dates
    application_date: datetime
    decision_date: Optional[datetime]
    
    class Config:
        from_attributes = True


class LoanDetailResponse(LoanResponse):
    """Detailed loan response with full info"""
    monthly_emi: Optional[Decimal]
    total_payable: Optional[Decimal]
    total_interest: Optional[Decimal]
    
    # AI Agent scores
    agent_document_score: Optional[Decimal]
    agent_credit_score: Optional[Decimal]
    agent_fraud_score: Optional[Decimal]


class LoanStatusUpdate(BaseModel):
    """Schema for updating loan status"""
    status: str
    notes: Optional[str] = None


class EMISchema(BaseModel):
    """Schema for EMI"""
    id: int
    emi_number: int
    due_date: datetime
    amount: Decimal
    principal: Decimal
    interest: Decimal
    status: str
    paid_date: Optional[datetime]
    paid_amount: Optional[Decimal]
    
    class Config:
        from_attributes = True


class LoanDocumentCreate(BaseModel):
    """Schema for uploading loan document"""
    document_type: str = Field(..., description="pan_card/aadhar/salary_slip/bank_statement")
    document_name: str


class LoanDocumentResponse(BaseModel):
    """Schema for loan document response"""
    id: int
    document_type: str
    document_name: str
    verification_status: str
    uploaded_at: datetime
    
    class Config:
        from_attributes = True


class LoanApplicationResponse(BaseModel):
    """Complete loan application response"""
    loan: LoanResponse
    emi_schedule: Optional[List[EMISchema]]
    documents: Optional[List[LoanDocumentResponse]]
    message: str


class EMICalculatorRequest(BaseModel):
    """Request for EMI calculation"""
    amount: float = Field(..., gt=0)
    interest_rate: float = Field(..., ge=0, le=100)
    term_months: int = Field(..., ge=12, le=60)


class EMICalculatorResponse(BaseModel):
    """EMI calculation response"""
    emi_amount: float
    total_interest: float
    total_payable: float
    schedule: Optional[List[dict]] = None
