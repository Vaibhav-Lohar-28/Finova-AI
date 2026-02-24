"""
Loan API Endpoints
Loan application, approval, and EMI management
"""
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, status
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import List, Optional
from datetime import datetime, timedelta
from decimal import Decimal
import logging

from app.database import get_db
from app.models.user import User
from app.models.loan import Loan, LoanDocument, EMI, LoanStatus
from app.schemas.loan import (
    LoanCreate, LoanResponse, LoanDetailResponse, LoanApplicationResponse,
    LoanStatusUpdate, EMISchema, LoanDocumentResponse, EMICalculatorRequest, EMICalculatorResponse
)
from app.api.v1.auth import get_current_user
from app.ml.default_predictor import get_predictor

logger = logging.getLogger(__name__)
router = APIRouter()


def calculate_emi(principal: float, annual_rate: float, months: int) -> dict:
    """
    Calculate EMI using standard formula
    EMI = P * r * (1+r)^n / ((1+r)^n - 1)
    """
    if annual_rate == 0:
        monthly_emi = principal / months
    else:
        monthly_rate = annual_rate / (12 * 100)
        emi = principal * monthly_rate * (1 + monthly_rate)**months / ((1 + monthly_rate)**months - 1)
        monthly_emi = emi
    
    total_payable = monthly_emi * months
    total_interest = total_payable - principal
    
    return {
        "emi_amount": round(monthly_emi, 2),
        "total_interest": round(total_interest, 2),
        "total_payable": round(total_payable, 2)
    }


def generate_emi_schedule(loan_id: int, principal: float, annual_rate: float, 
                          months: int, start_date: datetime) -> List[EMI]:
    """Generate EMI schedule for a loan"""
    emi_data = calculate_emi(principal, annual_rate, months)
    emi_amount = emi_data["emi_amount"]
    
    emis = []
    remaining_principal = principal
    monthly_rate = annual_rate / (12 * 100)
    
    for i in range(1, months + 1):
        # Calculate interest and principal for this month
        interest = remaining_principal * monthly_rate
        principal_paid = emi_amount - interest
        
        due_date = start_date + timedelta(days=30*i)
        
        emi = EMI(
            loan_id=loan_id,
            emi_number=i,
            due_date=due_date,
            amount=Decimal(str(emi_amount)),
            principal=Decimal(str(principal_paid)),
            interest=Decimal(str(interest))
        )
        emis.append(emi)
        
        remaining_principal -= principal_paid
    
    return emis


def generate_application_number(db: Session) -> str:
    """Generate unique application number"""
    timestamp = datetime.utcnow().strftime("%Y%m%d")
    # Get count of loans today
    count = db.query(Loan).filter(
        func.date(Loan.application_date) == datetime.utcnow().date()
    ).count()
    return f"FNV{timestamp}{str(count+1).zfill(4)}"


@router.post("/apply", response_model=LoanApplicationResponse, status_code=status.HTTP_201_CREATED)
async def apply_loan(
    loan_data: LoanCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Apply for a new loan
    
    - Creates loan application
    - Runs AI prediction
    - Auto-decision based on risk
    - Generates EMI schedule if approved
    """
    # Get AI prediction
    predictor = get_predictor()
    
    # Prepare features for prediction
    features = {
        "loan_amnt": loan_data.amount,
        "term_months": loan_data.term_months,
        "int_rate": 13.0,  # Default rate, will be updated
        "installment": 0,  # Will be calculated
        "annual_inc": loan_data.annual_income,
        "dti": loan_data.dti or 20.0,
        "fico_avg": loan_data.fico_score or 650,
        "loan_to_income": loan_data.amount / loan_data.annual_income,
        "delinq_2yrs": 0,
        "open_acc": 5,
        "pub_rec": 0,
        "revol_bal": 0,
        "revol_util": 30.0,
        "total_acc": 10,
        "emp_length_years": loan_data.employment_length,
        "grade_num": 5,
        "mort_acc": 0,
        "pub_rec_bankruptcies": 0
    }
    
    # Get prediction
    if predictor.model_loaded:
        prediction = predictor.predict(features)
        default_prob = prediction["default_probability"]
        risk_category = prediction["risk_category"]
        
        # AI Decision logic
        if risk_category == "low":
            ai_decision = "approved"
            interest_rate = 10.0
        elif risk_category == "medium":
            ai_decision = "approved"
            interest_rate = 14.0
        else:
            ai_decision = "under_review"
            interest_rate = 18.0
    else:
        default_prob = 0.5
        risk_category = "medium"
        ai_decision = "under_review"
        interest_rate = 15.0
    
    # Calculate EMI
    emi_data = calculate_emi(loan_data.amount, interest_rate, loan_data.term_months)
    
    # Create loan
    loan = Loan(
        user_id=current_user.id,
        application_number=generate_application_number(db),
        amount=Decimal(str(loan_data.amount)),
        term_months=loan_data.term_months,
        interest_rate=Decimal(str(interest_rate)),
        purpose=loan_data.purpose,
        purpose_description=loan_data.purpose_description,
        status=LoanStatus.APPROVED if ai_decision == "approved" else LoanStatus.UNDER_REVIEW,
        default_probability=Decimal(str(default_prob)),
        ai_decision=ai_decision,
        ai_score=Decimal(str(prediction.get("confidence", 0.5) * 100)),
        risk_category=risk_category,
        monthly_emi=Decimal(str(emi_data["emi_amount"])),
        total_interest=Decimal(str(emi_data["total_interest"])),
        total_payable=Decimal(str(emi_data["total_payable"]))
    )
    
    db.add(loan)
    db.commit()
    db.refresh(loan)
    
    # Generate EMI schedule if approved
    emi_schedule = []
    if ai_decision == "approved":
        emis = generate_emi_schedule(
            loan.id, 
            float(loan.amount), 
            float(loan.interest_rate), 
            loan.term_months, 
            datetime.utcnow()
        )
        for emi in emis:
            db.add(emi)
        db.commit()
        emi_schedule = emis
    
    logger.info(f"Loan application created: {loan.application_number} for user {current_user.email}")
    
    return {
        "loan": loan,
        "emi_schedule": emi_schedule,
        "documents": [],
        "message": f"Loan application submitted. Status: {loan.status}"
    }


@router.get("/my-loans", response_model=List[LoanResponse])
async def get_my_loans(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get all loans for current user"""
    loans = db.query(Loan).filter(Loan.user_id == current_user.id).all()
    return loans


@router.get("/{loan_id}", response_model=LoanDetailResponse)
async def get_loan(
    loan_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get loan details by ID"""
    loan = db.query(Loan).filter(
        Loan.id == loan_id,
        Loan.user_id == current_user.id
    ).first()
    
    if not loan:
        raise HTTPException(status_code=404, detail="Loan not found")
    
    return loan


@router.get("/{loan_id}/emi-schedule", response_model=List[EMISchema])
async def get_emi_schedule(
    loan_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get EMI schedule for a loan"""
    loan = db.query(Loan).filter(
        Loan.id == loan_id,
        Loan.user_id == current_user.id
    ).first()
    
    if not loan:
        raise HTTPException(status_code=404, detail="Loan not found")
    
    emis = db.query(EMI).filter(EMI.loan_id == loan_id).all()
    return emis


@router.post("/calculate-emi", response_model=EMICalculatorResponse)
async def calculate_emi_endpoint(request: EMICalculatorRequest):
    """Calculate EMI without creating a loan"""
    result = calculate_emi(request.amount, request.interest_rate, request.term_months)
    return EMICalculatorResponse(**result)


@router.post("/{loan_id}/upload-document")
async def upload_document(
    loan_id: int,
    document_type: str,
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Upload document for loan"""
    loan = db.query(Loan).filter(
        Loan.id == loan_id,
        Loan.user_id == current_user.id
    ).first()
    
    if not loan:
        raise HTTPException(status_code=404, detail="Loan not found")
    
    # Save file (in production, upload to S3)
    file_path = f"uploads/loans/{loan_id}/{file.filename}"
    
    document = LoanDocument(
        loan_id=loan_id,
        document_type=document_type,
        document_name=file.filename,
        file_path=file_path,
        file_size=0,  # Calculate from file
        mime_type=file.content_type
    )
    
    db.add(document)
    db.commit()
    
    return {"message": "Document uploaded", "document_id": document.id}


# Admin endpoints
@router.get("/admin/all", response_model=List[LoanResponse])
async def get_all_loans(
    status: Optional[str] = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get all loans (Admin only)"""
    if current_user.role not in ["admin", "manager"]:
        raise HTTPException(status_code=403, detail="Not authorized")
    
    query = db.query(Loan)
    if status:
        query = query.filter(Loan.status == status)
    
    return query.all()


@router.put("/admin/{loan_id}/status", response_model=LoanResponse)
async def update_loan_status(
    loan_id: int,
    update: LoanStatusUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Update loan status (Admin only)"""
    if current_user.role not in ["admin", "manager"]:
        raise HTTPException(status_code=403, detail="Not authorized")
    
    loan = db.query(Loan).filter(Loan.id == loan_id).first()
    if not loan:
        raise HTTPException(status_code=404, detail="Loan not found")
    
    loan.status = update.status
    if update.notes:
        loan.admin_notes = update.notes
    
    db.commit()
    db.refresh(loan)
    
    return loan
