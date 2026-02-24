"""
Public ML API Endpoints (No Authentication Required)
For testing and demo purposes
"""
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from typing import Dict, Any

from app.ml.default_predictor import get_predictor

router = APIRouter()


class PredictionRequest(BaseModel):
    loan_amnt: float = Field(default=10000, gt=0)
    term_months: int = Field(default=36, ge=12, le=60)
    int_rate: float = Field(default=13.0, ge=0, le=100)
    installment: float = Field(default=300, gt=0)
    annual_inc: float = Field(default=50000, gt=0)
    dti: float = Field(default=20.0, ge=0, le=100)
    fico_avg: float = Field(default=650, ge=300, le=850)
    loan_to_income: float = Field(default=0.2, ge=0)
    delinq_2yrs: int = Field(default=0, ge=0)
    open_acc: int = Field(default=5, ge=0)
    pub_rec: int = Field(default=0, ge=0)
    revol_bal: float = Field(default=5000, ge=0)
    revol_util: float = Field(default=30.0, ge=0, le=1000)
    total_acc: int = Field(default=10, ge=0)
    emp_length_years: int = Field(default=5, ge=0)
    grade_num: int = Field(default=5, ge=1, le=7)
    mort_acc: int = Field(default=0, ge=0)
    pub_rec_bankruptcies: int = Field(default=0, ge=0)


class PredictionResponse(BaseModel):
    default_probability: float
    will_default: bool
    risk_category: str
    confidence: float
    model_version: str = "1.0.0"


@router.post("/predict", response_model=PredictionResponse)
async def predict_default_public(request: PredictionRequest):
    """
    PUBLIC: Predict loan default probability (No authentication required)
    
    This endpoint is for testing and demo purposes.
    
    Example:
        - Low Risk: FICO 750, DTI 15%, Interest 8%
        - High Risk: FICO 600, DTI 40%, Interest 20%
    """
    predictor = get_predictor()
    
    if not predictor.model_loaded:
        raise HTTPException(
            status_code=503,
            detail="Model not loaded. Please train the model first."
        )
    
    features = request.dict()
    result = predictor.predict(features)
    
    return {
        "default_probability": result["default_probability"],
        "will_default": result["will_default"],
        "risk_category": result["risk_category"],
        "confidence": result["confidence"],
        "model_version": "1.0.0"
    }


@router.get("/model-status")
async def model_status():
    """Get model status and info (Public)"""
    predictor = get_predictor()
    info = predictor.get_model_info()
    
    return {
        "status": "loaded" if predictor.model_loaded else "not_loaded",
        "model_type": info.get("model_type"),
        "version": info.get("version"),
        "auc_roc": info.get("metrics", {}).get("auc_roc"),
        "accuracy": info.get("metrics", {}).get("accuracy")
    }


@router.get("/test-examples")
async def get_test_examples():
    """Get example inputs for testing"""
    return {
        "low_risk": {
            "description": "Low risk borrower - Should be approved",
            "features": {
                "loan_amnt": 10000,
                "int_rate": 8.5,
                "fico_avg": 750,
                "dti": 15.0,
                "grade_num": 6,
                "annual_inc": 80000
            }
        },
        "medium_risk": {
            "description": "Medium risk borrower - Review needed",
            "features": {
                "loan_amnt": 15000,
                "int_rate": 13.0,
                "fico_avg": 680,
                "dti": 28.0,
                "grade_num": 4,
                "annual_inc": 60000
            }
        },
        "high_risk": {
            "description": "High risk borrower - Likely to default",
            "features": {
                "loan_amnt": 20000,
                "int_rate": 22.0,
                "fico_avg": 580,
                "dti": 45.0,
                "grade_num": 2,
                "annual_inc": 40000
            }
        }
    }
