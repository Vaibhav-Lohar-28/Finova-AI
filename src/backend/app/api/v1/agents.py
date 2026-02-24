"""
AI Agents API Endpoints
Multi-Agent AI System using FREE local LLMs (Ollama)
"""
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from typing import Dict, Any, Optional
import logging

from app.core.security import get_current_user
from app.models.user import User
from app.ai_agents.local_llm import (
    get_ai_agents, 
    get_loan_advice, 
    analyze_application_risk,
    ask_support
)

logger = logging.getLogger(__name__)
router = APIRouter()


# Request/Response Models
class LoanAdviceRequest(BaseModel):
    annual_income: float
    employment_type: str
    credit_score: int
    purpose: str
    loan_amount: float


class RiskAnalysisRequest(BaseModel):
    applicant_name: str
    annual_income: float
    employment_type: str
    employment_length: int
    loan_amount: float
    loan_purpose: str
    credit_score: int
    existing_debt: float
    dti_ratio: float


class SupportQueryRequest(BaseModel):
    query: str
    context: Optional[Dict[str, Any]] = None


class AgentResponse(BaseModel):
    success: bool
    result: str
    agent_type: str
    processing_time_ms: Optional[int] = None


class LoanReviewRequest(BaseModel):
    application_data: Dict[str, Any]


# Health check for Ollama
@router.get("/health")
async def agents_health():
    """Check if AI agents are available"""
    try:
        # Try to initialize agents
        agents = get_ai_agents()
        return {
            "status": "healthy",
            "llm_type": "local (ollama)",
            "model": agents.llm_manager.model_name,
            "agents_available": [
                "loan_advisor",
                "risk_analyst", 
                "document_processor",
                "support_agent"
            ],
            "cost": "FREE - Using local LLM"
        }
    except Exception as e:
        return {
            "status": "unhealthy",
            "error": str(e),
            "message": "Make sure Ollama is running locally"
        }


@router.post("/loan-advice", response_model=AgentResponse)
async def get_loan_advice_endpoint(
    request: LoanAdviceRequest,
    current_user: User = Depends(get_current_user)
):
    """
    Get personalized loan advice from AI Loan Advisor
    Uses FREE local LLM - no API costs!
    """
    try:
        import time
        start_time = time.time()
        
        customer_profile = {
            "annual_income": request.annual_income,
            "employment_type": request.employment_type,
            "credit_score": request.credit_score,
            "purpose": request.purpose,
            "loan_amount": request.loan_amount
        }
        
        result = get_loan_advice(customer_profile)
        
        processing_time = int((time.time() - start_time) * 1000)
        
        return AgentResponse(
            success=True,
            result=result,
            agent_type="loan_advisor",
            processing_time_ms=processing_time
        )
        
    except Exception as e:
        logger.error(f"Loan advice error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"AI Agent error: {str(e)}. Make sure Ollama is running."
        )


@router.post("/risk-analysis", response_model=AgentResponse)
async def analyze_risk_endpoint(
    request: RiskAnalysisRequest,
    current_user: User = Depends(get_current_user)
):
    """
    Analyze loan application risk using AI Risk Analyst
    Uses FREE local LLM - no API costs!
    """
    try:
        import time
        start_time = time.time()
        
        application_data = {
            "applicant_name": request.applicant_name,
            "annual_income": request.annual_income,
            "employment_type": request.employment_type,
            "employment_length": request.employment_length,
            "loan_amount": request.loan_amount,
            "loan_purpose": request.loan_purpose,
            "credit_score": request.credit_score,
            "existing_debt": request.existing_debt,
            "dti_ratio": request.dti_ratio
        }
        
        result = analyze_application_risk(application_data)
        
        processing_time = int((time.time() - start_time) * 1000)
        
        return AgentResponse(
            success=True,
            result=result,
            agent_type="risk_analyst",
            processing_time_ms=processing_time
        )
        
    except Exception as e:
        logger.error(f"Risk analysis error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"AI Agent error: {str(e)}. Make sure Ollama is running."
        )


@router.post("/support", response_model=AgentResponse)
async def customer_support_endpoint(
    request: SupportQueryRequest,
    current_user: User = Depends(get_current_user)
):
    """
    Get AI-powered customer support
    Uses FREE local LLM - no API costs!
    """
    try:
        import time
        start_time = time.time()
        
        result = ask_support(request.query, request.context)
        
        processing_time = int((time.time() - start_time) * 1000)
        
        return AgentResponse(
            success=True,
            result=result,
            agent_type="support_agent",
            processing_time_ms=processing_time
        )
        
    except Exception as e:
        logger.error(f"Support query error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"AI Agent error: {str(e)}. Make sure Ollama is running."
        )


@router.post("/collaborative-review")
async def collaborative_review_endpoint(
    request: LoanReviewRequest,
    current_user: User = Depends(get_current_user)
):
    """
    Multi-agent collaborative loan review
    All agents work together for comprehensive analysis
    Uses FREE local LLMs - no API costs!
    """
    try:
        import time
        start_time = time.time()
        
        agents = get_ai_agents()
        result = agents.collaborate_loan_review(request.application_data)
        
        processing_time = int((time.time() - start_time) * 1000)
        
        return {
            "success": True,
            "result": result["review_result"],
            "agents_involved": result["agents_involved"],
            "status": result["status"],
            "processing_time_ms": processing_time,
            "cost": "FREE - Using local LLM"
        }
        
    except Exception as e:
        logger.error(f"Collaborative review error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"AI Agent error: {str(e)}. Make sure Ollama is running."
        )


@router.get("/models")
async def list_available_models():
    """List available local LLM models"""
    return {
        "recommended_models": [
            {
                "name": "mistral",
                "description": "Best balance of speed and quality",
                "size": "4GB",
                "command": "ollama pull mistral"
            },
            {
                "name": "llama2",
                "description": "Meta's Llama 2 - good for general tasks",
                "size": "3.8GB",
                "command": "ollama pull llama2"
            },
            {
                "name": "codellama",
                "description": "Specialized for code and logic",
                "size": "3.8GB",
                "command": "ollama pull codellama"
            },
            {
                "name": "neural-chat",
                "description": "Good for conversational tasks",
                "size": "4GB",
                "command": "ollama pull neural-chat"
            }
        ],
        "current_model": "mistral",
        "installation_guide": "https://ollama.ai/download"
    }
