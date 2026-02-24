"""
Finova - Loan AI Management System
Main FastAPI Application Entry Point
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from loguru import logger

from app.config import settings
from app.database import init_db


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Application lifespan manager.
    Handles startup and shutdown events.
    """
    # Startup
    logger.info(f"Starting {settings.APP_NAME}...")
    logger.info(f"Debug mode: {settings.DEBUG}")
    
    # Initialize database tables (for dev only - use Alembic in production)
    try:
        init_db()
        logger.info("Database initialized")
    except Exception as e:
        logger.warning(f"Database initialization skipped: {e}")
    
    yield
    
    # Shutdown
    logger.info("Shutting down...")


# Create FastAPI application
app = FastAPI(
    title=settings.APP_NAME,
    description="""
    AI-powered Loan Management System
    
    ## Features
    - ML-powered default prediction (94%+ accuracy)
    - End-to-end loan processing
    - Real-time analytics dashboard
    - Multi-agent AI system (CrewAI)
    - RAG-based chatbot
    - Automated EMI tracking
    """,
    version="0.1.0",
    lifespan=lifespan,
    docs_url="/docs" if settings.DEBUG else None,
    redoc_url="/redoc" if settings.DEBUG else None,
)

# CORS Middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.FRONTEND_URL, "http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
    allow_headers=["*"],
)

# Import and include routers
from app.api.v1 import health, auth, ml, ml_public, loans, credit_score, emis, agents, chatbot, advanced_ml

app.include_router(health.router, prefix="/health", tags=["Health"])
app.include_router(auth.router, prefix="/api/v1/auth", tags=["Authentication"])
app.include_router(ml.router, prefix="/api/v1/ml", tags=["Machine Learning"])
app.include_router(ml_public.router, prefix="/api/v1/public/ml", tags=["ML Public (No Auth)"])
app.include_router(loans.router, prefix="/api/v1/loans", tags=["Loans"])
app.include_router(credit_score.router, prefix="/api/v1/credit-score", tags=["Credit Score & Segmentation"])
app.include_router(emis.router, prefix="/api/v1/emis", tags=["EMI Management"])
app.include_router(agents.router, prefix="/api/v1/agents", tags=["AI Agents - FREE Local LLM"])
app.include_router(chatbot.router, prefix="/api/v1/chatbot", tags=["RAG Chatbot - FREE Local LLM"])
app.include_router(advanced_ml.router, prefix="/api/v1/advanced-ml", tags=["Advanced ML - GNN, Federated, A/B Testing"])


@app.get("/")
async def root():
    """Root endpoint - API information"""
    return {
        "name": settings.APP_NAME,
        "version": "0.1.0",
        "status": "operational",
        "docs": "/docs",
        "endpoints": {
            "health": "/health",
            "auth": "/api/v1/auth",
        }
    }


@app.get("/api/v1")
async def api_info():
    """API Version information"""
    return {
        "version": "v1",
        "status": "stable",
        "features": [
            "authentication",
            "loan-management",
            "ml-prediction",
            "credit-scoring",
            "customer-segmentation",
            "emi-automation",
            "multi-agent-ai-free",
        ]
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.DEBUG
    )
