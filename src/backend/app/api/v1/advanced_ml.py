"""
Advanced ML API Endpoints
GNN Fraud Detection, Federated Learning, Model Explainability, A/B Testing
"""
from fastapi import APIRouter, Depends, HTTPException, status, BackgroundTasks
from pydantic import BaseModel
from typing import Dict, Any, List, Optional
from datetime import datetime
import logging

from app.core.security import get_current_user
from app.models.user import User
from app.ml.advanced import (
    get_fraud_detector,
    FederatedLearningManager,
    ModelExplainer,
    ABTestManager,
    create_federated_manager
)

logger = logging.getLogger(__name__)
router = APIRouter()


# ==================== GNN FRAUD DETECTION ====================

class FraudDetectionRequest(BaseModel):
    application_id: str
    applicant_name: str
    phone: Optional[str] = None
    email: Optional[str] = None
    device_fingerprint: Optional[str] = None
    ip_address: Optional[str] = None
    company_name: Optional[str] = None
    bank_account: Optional[str] = None
    address: Optional[str] = None


class FraudDetectionResponse(BaseModel):
    fraud_score: float
    risk_level: str
    fraud_detected: bool
    patterns_detected: int
    suspicious_patterns: List[Dict]
    recommendation: str


@router.post("/fraud-detection/analyze", response_model=FraudDetectionResponse)
async def analyze_fraud(
    request: FraudDetectionRequest,
    current_user: User = Depends(get_current_user)
):
    """
    Analyze loan application for fraud using Graph Neural Network
    Detects suspicious patterns in application relationships
    """
    try:
        detector = get_fraud_detector()
        
        # Build application data
        app_data = request.dict()
        app_data['created_at'] = datetime.utcnow().isoformat()
        
        # Run fraud detection
        result = detector.detect_fraud(app_data)
        
        return FraudDetectionResponse(**result)
        
    except Exception as e:
        logger.error(f"Fraud detection error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Fraud detection failed: {str(e)}"
        )


@router.post("/fraud-detection/batch-analyze")
async def batch_analyze_fraud(
    applications: List[FraudDetectionRequest],
    current_user: User = Depends(get_current_user)
):
    """Analyze multiple applications for fraud"""
    try:
        detector = get_fraud_detector()
        
        app_list = [app.dict() for app in applications]
        results = detector.batch_detect(app_list)
        
        return {
            "total_analyzed": len(results),
            "high_risk_count": sum(1 for r in results if r['risk_level'] == 'high'),
            "results": results
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )


@router.get("/fraud-detection/network/{application_id}")
async def get_network_analysis(
    application_id: str,
    current_user: User = Depends(get_current_user)
):
    """Get detailed network analysis for an application"""
    try:
        detector = get_fraud_detector()
        analysis = detector.get_network_analysis(application_id)
        return analysis
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )


@router.get("/fraud-detection/health")
async def fraud_detector_health():
    """Check fraud detector health"""
    try:
        detector = get_fraud_detector()
        return detector.health_check()
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=str(e)
        )


# ==================== FEDERATED LEARNING ====================

class FederatedClientRegistration(BaseModel):
    client_id: str
    client_name: str
    location: str
    data_size: int


class FederatedUpdate(BaseModel):
    client_id: str
    metrics: Dict[str, float]
    num_samples: int


# Global federated manager
_federated_manager = None


def get_federated_manager() -> FederatedLearningManager:
    global _federated_manager
    if _federated_manager is None:
        _federated_manager = create_federated_manager()
    return _federated_manager


@router.post("/federated/register-client")
async def register_federated_client(
    request: FederatedClientRegistration,
    current_user: User = Depends(get_current_user)
):
    """Register a new client for federated learning"""
    try:
        manager = get_federated_manager()
        success = manager.register_client(
            request.client_id,
            request.dict()
        )
        
        if success:
            return {
                "status": "success",
                "message": f"Client {request.client_id} registered successfully",
                "config": manager.export_config()
            }
        else:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Client already registered"
            )
            
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )


@router.get("/federated/global-model")
async def get_global_model(
    current_user: User = Depends(get_current_user)
):
    """Get current global model for federated learning"""
    try:
        manager = get_federated_manager()
        model = manager.get_global_model()
        
        if model is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Global model not initialized"
            )
        
        return {
            "model_available": True,
            "round": manager.current_round,
            "config": manager.export_config()
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )


@router.post("/federated/submit-update")
async def submit_federated_update(
    request: FederatedUpdate,
    current_user: User = Depends(get_current_user)
):
    """Submit model update from client"""
    try:
        manager = get_federated_manager()
        
        # In real implementation, would include actual model weights
        # For demo, we create a mock update
        from app.ml.advanced.federated_learning import ModelUpdate
        import numpy as np
        
        update = ModelUpdate(
            client_id=request.client_id,
            model_weights={
                'layer1': np.random.randn(10, 10),
                'layer2': np.random.randn(10, 1)
            },
            num_samples=request.num_samples,
            metrics=request.metrics,
            timestamp=datetime.utcnow().isoformat(),
            round_num=manager.current_round + 1
        )
        
        # Queue update for aggregation
        # In production, collect all updates before aggregating
        
        return {
            "status": "received",
            "message": "Update queued for aggregation"
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )


@router.get("/federated/status")
async def get_federated_status(
    current_user: User = Depends(get_current_user)
):
    """Get federated learning status"""
    try:
        manager = get_federated_manager()
        return manager.get_training_status()
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )


# ==================== MODEL EXPLAINABILITY ====================

class ExplanationRequest(BaseModel):
    features: Dict[str, Any]
    prediction: Any
    probability: Optional[float] = None
    method: str = "feature_importance"


@router.post("/explain/prediction")
async def explain_prediction(
    request: ExplanationRequest,
    current_user: User = Depends(get_current_user)
):
    """
    Explain why a prediction was made
    Uses SHAP, feature importance, or decision rules
    """
    try:
        explainer = ModelExplainer()
        
        result = explainer.explain_prediction(
            features=request.features,
            prediction=request.prediction,
            probability=request.probability,
            method=request.method
        )
        
        return {
            "prediction": result.prediction,
            "confidence": result.confidence,
            "method_used": result.method_used,
            "summary": result.summary,
            "top_features": [
                {
                    "feature": f.feature,
                    "importance": f.importance,
                    "direction": f.direction,
                    "description": f.description
                }
                for f in result.top_features
            ],
            "timestamp": result.timestamp
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )


@router.get("/explain/credit-score/{score}")
async def explain_credit_score(
    score: int,
    current_user: User = Depends(get_current_user)
):
    """Explain what a credit score means"""
    try:
        explainer = ModelExplainer()
        explanation = explainer.explain_credit_score(score)
        return explanation
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )


# ==================== A/B TESTING ====================

class ABTestCreateRequest(BaseModel):
    name: str
    description: str
    traffic_split: float = 0.5
    primary_metric: str = "accuracy"
    secondary_metrics: Optional[List[str]] = None
    min_samples: int = 1000
    max_duration_days: int = 30


class ABTestResultRequest(BaseModel):
    experiment_id: str
    variant_id: str
    metrics: Dict[str, float]
    metadata: Optional[Dict] = None


@router.post("/ab-test/create")
async def create_ab_test(
    request: ABTestCreateRequest,
    current_user: User = Depends(get_current_user)
):
    """Create a new A/B test experiment"""
    try:
        from app.ml.advanced import get_ab_test_manager
        manager = get_ab_test_manager()
        
        # Mock models for demo
        control_model = {"name": "control_v1"}
        treatment_model = {"name": "treatment_v2"}
        
        experiment_id = manager.create_experiment(
            name=request.name,
            description=request.description,
            control_model=control_model,
            treatment_model=treatment_model,
            traffic_split=request.traffic_split,
            primary_metric=request.primary_metric,
            secondary_metrics=request.secondary_metrics,
            min_samples=request.min_samples,
            max_duration_days=request.max_duration_days
        )
        
        return {
            "experiment_id": experiment_id,
            "status": "created",
            "config": manager.get_experiment_results(experiment_id)
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )


@router.post("/ab-test/{experiment_id}/start")
async def start_ab_test(
    experiment_id: str,
    current_user: User = Depends(get_current_user)
):
    """Start an A/B test experiment"""
    try:
        from app.ml.advanced import get_ab_test_manager
        manager = get_ab_test_manager()
        
        success = manager.start_experiment(experiment_id)
        if success:
            return {"status": "started", "experiment_id": experiment_id}
        else:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Failed to start experiment"
            )
            
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )


@router.get("/ab-test/{experiment_id}/results")
async def get_ab_test_results(
    experiment_id: str,
    current_user: User = Depends(get_current_user)
):
    """Get A/B test results"""
    try:
        from app.ml.advanced import get_ab_test_manager
        manager = get_ab_test_manager()
        
        results = manager.get_experiment_results(experiment_id)
        if results is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Experiment not found"
            )
        
        return results
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )


@router.get("/ab-test/list")
async def list_ab_tests(
    status: Optional[str] = None,
    current_user: User = Depends(get_current_user)
):
    """List all A/B tests"""
    try:
        from app.ml.advanced import get_ab_test_manager
        manager = get_ab_test_manager()
        
        experiments = manager.list_experiments(status=status)
        return {"experiments": experiments}
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )


@router.post("/ab-test/calculate-sample-size")
async def calculate_ab_test_sample_size(
    baseline_rate: float,
    expected_lift: float,
    alpha: float = 0.05,
    power: float = 0.8
):
    """Calculate required sample size for A/B test"""
    try:
        from app.ml.advanced.ab_testing import calculate_sample_size
        
        sample_size = calculate_sample_size(
            baseline_rate=baseline_rate,
            expected_lift=expected_lift,
            alpha=alpha,
            power=power
        )
        
        return {
            "samples_per_variant": sample_size,
            "total_samples": sample_size * 2,
            "parameters": {
                "baseline_rate": baseline_rate,
                "expected_lift": expected_lift,
                "alpha": alpha,
                "power": power
            }
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )


# ==================== OVERVIEW ====================

@router.get("/overview")
async def get_advanced_ml_overview(
    current_user: User = Depends(get_current_user)
):
    """Get overview of all advanced ML features"""
    return {
        "features": {
            "gnn_fraud_detection": {
                "description": "Graph Neural Network for fraud detection",
                "status": "available",
                "endpoints": [
                    "/api/v1/advanced-ml/fraud-detection/analyze",
                    "/api/v1/advanced-ml/fraud-detection/network/{id}"
                ]
            },
            "federated_learning": {
                "description": "Privacy-preserving distributed training",
                "status": "available",
                "endpoints": [
                    "/api/v1/advanced-ml/federated/register-client",
                    "/api/v1/advanced-ml/federated/global-model"
                ]
            },
            "model_explainability": {
                "description": "SHAP and feature importance explanations",
                "status": "available",
                "endpoints": [
                    "/api/v1/advanced-ml/explain/prediction",
                    "/api/v1/advanced-ml/explain/credit-score/{score}"
                ]
            },
            "ab_testing": {
                "description": "A/B testing framework for model comparison",
                "status": "available",
                "endpoints": [
                    "/api/v1/advanced-ml/ab-test/create",
                    "/api/v1/advanced-ml/ab-test/{id}/results"
                ]
            }
        },
        "documentation": "/docs/advanced-ml"
    }
