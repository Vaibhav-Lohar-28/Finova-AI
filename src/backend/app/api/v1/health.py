"""
Health Check Endpoints
Monitor system status and dependencies
"""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from redis import Redis
import os

from app.database import get_db
from app.config import settings

router = APIRouter()

# Redis client (lazy initialization)
_redis_client = None

def get_redis() -> Redis:
    """Get or create Redis client"""
    global _redis_client
    if _redis_client is None:
        _redis_client = Redis.from_url(settings.REDIS_URL, decode_responses=True)
    return _redis_client


@router.get("")
async def health_check():
    """Basic health check"""
    return {
        "status": "healthy",
        "service": "finova-api",
        "version": "0.1.0",
        "environment": "development" if settings.DEBUG else "production"
    }


@router.get("/ready")
async def readiness_check(db: Session = Depends(get_db)):
    """Readiness probe - checks all dependencies"""
    checks = {
        "database": False,
        "redis": False,
    }
    
    # Check database
    try:
        from sqlalchemy import text
        db.execute(text("SELECT 1"))
        checks["database"] = True
    except Exception as e:
        checks["database"] = f"error: {str(e)}"
    
    # Check Redis
    try:
        redis = get_redis()
        redis.ping()
        checks["redis"] = True
    except Exception as e:
        checks["redis"] = f"error: {str(e)}"
    
    all_healthy = all(v is True for v in checks.values())
    
    return {
        "status": "ready" if all_healthy else "not_ready",
        "checks": checks
    }


@router.get("/live")
async def liveness_check():
    """Liveness probe - Kubernetes style"""
    return {
        "status": "alive",
        "timestamp": __import__('datetime').datetime.now().isoformat()
    }
