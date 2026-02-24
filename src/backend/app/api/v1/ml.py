"""
Machine Learning API Endpoints
Prediction and model information endpoints
"""
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from typing import Dict, Any, List, Optional

from app.ml.default_predictor import get_predictor, DefaultPredictor
from app.api.v1.auth import get_current_user
from app.models.user import User

router = APIRouter()


# Request/Response Schemas
class PredictionRequest(BaseModel):
    """Schema for default prediction request"""
    loan_amnt: float = Field(..., gt=0, description="Loan amount requested")
    term_months: int = Field(default=36, ge=12, le=60, description="Loan term in months")
    int_rate: float = Field(..., ge=0, le=100, description="Interest rate (%)")
    installment: float = Field(..., gt=0, description="Monthly installment amount")
    annual_inc: float = Field(..., gt=0, description="Annual income")
    dti: float = Field(..., ge=0, le=100, description="Debt-to-income ratio")
    fico_avg: float = Field(..., ge=300, le=850, description="FICO credit score")
    loan_to_income: float = Field(default=0, ge=0, description="Loan to income ratio")
    delinq_2yrs: int = Field(default=0, ge=0, description="Delinquencies in last 2 years")
    open_acc: int = Field(default=0, ge=0, description="Number of open credit accounts")
    pub_rec: int = Field(default=0, ge=0, description="Number of public records")
    revol_bal: float = Field(default=0, ge=0, description="Revolving balance")
    revol_util: float = Field(default=0, ge=0, le=1000, description="Revolving utilization (%)")
    total_acc: int = Field(default=0, ge=0, description="Total credit accounts")
    emp_length_years: int = Field(default=0, ge=0, description="Employment length in years")
    grade_num: int = Field(default=5, ge=1, le=7, description="Loan grade (1-7, 7=best)")
    mort_acc: int = Field(default=0, ge=0, description="Number of mortgage accounts")
    pub_rec_bankruptcies: int = Field(default=0, ge=0, description="Number of bankruptcies")


class PredictionResponse(BaseModel):
    """Schema for default prediction response"""
    default_probability: float = Field(..., description="Probability of default (0-1)")
    will_default: bool = Field(..., description="Binary prediction")
    risk_category: str = Field(..., description="Risk category: low/medium/high")
    confidence: float = Field(..., description="Model confidence (0-1)")
    missing_features: Optional[List[str]] = Field(None, description="Any missing features")


class ModelInfoResponse(BaseModel):
    """Schema for model information"""
    status: str
    model_type: Optional[str] = None
    version: Optional[str] = None
    created_at: Optional[str] = None
    training_samples: Optional[int] = None
    features: Optional[List[str]] = None
    metrics: Optional[Dict[str, float]] = None


class FeatureImportanceResponse(BaseModel):
    """Schema for feature importance"""
    feature: str
    importance: float


@router.post("/predict-default", response_model=PredictionResponse)
async def predict_default(
    request: PredictionRequest,
    current_user: User = Depends(get_current_user)
):
    """
    Predict loan default probability
    
    - Requires authentication
    - Returns default probability and risk category
    - Uses trained XGBoost model
    """
    predictor = get_predictor()
    
    if not predictor.model_loaded:
        raise HTTPException(
            status_code=503,
            detail="Model not loaded. Please train the model first."
        )
    
    # Convert request to dict
    features = request.dict()
    
    # Make prediction
    result = predictor.predict(features)
    
    if 'error' in result:
        raise HTTPException(status_code=500, detail=result['error'])
    
    return result


@router.get("/model-info", response_model=ModelInfoResponse)
async def get_model_info(current_user: User = Depends(get_current_user)):
    """
    Get information about the loaded ML model
    
    Returns model type, version, metrics, and feature list
    """
    predictor = get_predictor()
    return predictor.get_model_info()


@router.get("/feature-importance", response_model=List[FeatureImportanceResponse])
async def get_feature_importance(current_user: User = Depends(get_current_user)):
    """
    Get feature importance from the model
    
    Returns sorted list of features by importance
    """
    predictor = get_predictor()
    
    if not predictor.model_loaded:
        raise HTTPException(
            status_code=503,
            detail="Model not loaded"
        )
    
    importance = predictor.get_feature_importance()
    
    # Sort by importance (descending)
    sorted_importance = sorted(
        importance.items(),
        key=lambda x: x[1],
        reverse=True
    )
    
    return [
        {"feature": feature, "importance": importance}
        for feature, importance in sorted_importance
    ]


@router.post("/predict-batch")
async def predict_batch(
    requests: List[PredictionRequest],
    current_user: User = Depends(get_current_user)
):
    """
    Predict default for multiple loan applications
    
    - Requires authentication
    - Accepts list of loan applications
    - Returns list of predictions
    """
    predictor = get_predictor()
    
    if not predictor.model_loaded:
        raise HTTPException(
            status_code=503,
            detail="Model not loaded"
        )
    
    features_list = [req.dict() for req in requests]
    results = predictor.predict_batch(features_list)
    
    return {
        "predictions": results,
        "count": len(results)
    }


@router.get("/health")
async def ml_health_check():
    """Health check for ML service"""
    predictor = get_predictor()
    
    return {
        "status": "healthy" if predictor.model_loaded else "model_not_loaded",
        "model_loaded": predictor.model_loaded,
        "model_type": predictor.metadata.get("model_type") if predictor.model_loaded else None
    }
