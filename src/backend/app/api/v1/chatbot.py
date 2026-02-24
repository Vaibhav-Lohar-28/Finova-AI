"""
RAG Chatbot API Endpoints
Provides intelligent conversational AI for loan queries
100% FREE using local LLMs!
"""
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from typing import List, Dict, Any, Optional
from datetime import datetime
import logging

from app.core.security import get_current_user
from app.models.user import User
from app.rag.chatbot import get_chatbot, ask_finova

logger = logging.getLogger(__name__)
router = APIRouter()


# Request/Response Models
class ChatRequest(BaseModel):
    message: str
    session_id: Optional[str] = None
    chat_history: Optional[List[Dict[str, str]]] = []


class ChatResponse(BaseModel):
    success: bool
    answer: str
    sources: List[Dict[str, Any]]
    confidence: str
    model_used: str
    cost: str
    timestamp: str


class ChatSession(BaseModel):
    session_id: str
    created_at: str
    message_count: int


class ChatbotHealth(BaseModel):
    status: str
    embedding_service: Dict[str, Any]
    document_count: int
    vector_store: str
    cost: str


# In-memory session storage (use Redis in production)
chat_sessions: Dict[str, Dict] = {}


@router.get("/health", response_model=ChatbotHealth)
async def chatbot_health():
    """
    Check RAG chatbot health status
    """
    try:
        chatbot = get_chatbot()
        health = chatbot.health_check()
        return health
    except Exception as e:
        logger.error(f"Health check failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=f"Chatbot service unavailable: {str(e)}"
        )


@router.post("/chat", response_model=ChatResponse)
async def chat_endpoint(
    request: ChatRequest,
    current_user: User = Depends(get_current_user)
):
    """
    Chat with Finova AI Assistant
    Provides intelligent answers about loans, EMIs, credit scores
    
    **FREE** - Uses local LLM and embeddings, no API costs!
    """
    try:
        chatbot = get_chatbot()
        
        # Get or create session
        session_id = request.session_id or f"session_{current_user.id}_{datetime.utcnow().timestamp()}"
        
        # Process chat
        result = chatbot.chat(
            query=request.message,
            chat_history=request.chat_history
        )
        
        # Update session
        if session_id not in chat_sessions:
            chat_sessions[session_id] = {
                "user_id": current_user.id,
                "created_at": datetime.utcnow().isoformat(),
                "messages": []
            }
        
        chat_sessions[session_id]["messages"].append({
            "role": "user",
            "content": request.message,
            "timestamp": datetime.utcnow().isoformat()
        })
        chat_sessions[session_id]["messages"].append({
            "role": "assistant",
            "content": result["answer"],
            "timestamp": datetime.utcnow().isoformat()
        })
        
        return ChatResponse(
            success=True,
            answer=result["answer"],
            sources=result["sources"],
            confidence=result["confidence"],
            model_used=result.get("model_used", "mistral-local"),
            cost="FREE",
            timestamp=datetime.utcnow().isoformat()
        )
        
    except Exception as e:
        logger.error(f"Chat error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Chatbot error: {str(e)}"
        )


@router.post("/chat/public")
async def chat_public_endpoint(request: ChatRequest):
    """
    Public chat endpoint (no authentication required)
    Limited functionality for anonymous users
    """
    try:
        chatbot = get_chatbot()
        result = chatbot.chat(query=request.message)
        
        return {
            "success": True,
            "answer": result["answer"],
            "confidence": result["confidence"],
            "cost": "FREE",
            "note": "Login for personalized assistance"
        }
        
    except Exception as e:
        logger.error(f"Public chat error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Chatbot error: {str(e)}"
        )


@router.get("/suggestions")
async def get_suggestions(current_user: User = Depends(get_current_user)):
    """
    Get suggested starter questions
    """
    try:
        chatbot = get_chatbot()
        suggestions = chatbot.get_suggested_questions()
        return {
            "suggestions": suggestions,
            "total": len(suggestions)
        }
    except Exception as e:
        logger.error(f"Suggestions error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )


@router.get("/history/{session_id}")
async def get_chat_history(
    session_id: str,
    current_user: User = Depends(get_current_user)
):
    """
    Get chat history for a session
    """
    if session_id not in chat_sessions:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Chat session not found"
        )
    
    session = chat_sessions[session_id]
    
    # Verify user owns this session
    if session.get("user_id") != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied"
        )
    
    return {
        "session_id": session_id,
        "created_at": session["created_at"],
        "message_count": len(session["messages"]),
        "messages": session["messages"]
    }


@router.get("/sessions")
async def get_user_sessions(current_user: User = Depends(get_current_user)):
    """
    Get all chat sessions for current user
    """
    user_sessions = [
        {
            "session_id": sid,
            "created_at": session["created_at"],
            "message_count": len(session["messages"])
        }
        for sid, session in chat_sessions.items()
        if session.get("user_id") == current_user.id
    ]
    
    return {
        "sessions": user_sessions,
        "total": len(user_sessions)
    }


@router.delete("/sessions/{session_id}")
async def delete_session(
    session_id: str,
    current_user: User = Depends(get_current_user)
):
    """
    Delete a chat session
    """
    if session_id not in chat_sessions:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Session not found"
        )
    
    session = chat_sessions[session_id]
    if session.get("user_id") != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied"
        )
    
    del chat_sessions[session_id]
    
    return {"message": "Session deleted successfully"}


@router.post("/feedback")
async def submit_feedback(
    message_id: str,
    rating: int,  # 1-5
    feedback: Optional[str] = None,
    current_user: User = Depends(get_current_user)
):
    """
    Submit feedback for a chatbot response
    """
    # Store feedback (implement proper storage in production)
    logger.info(f"Feedback received: {rating}/5 for message {message_id}")
    
    return {
        "success": True,
        "message": "Thank you for your feedback!"
    }


@router.get("/stats")
async def get_chatbot_stats(current_user: User = Depends(get_current_user)):
    """
    Get chatbot usage statistics
    Admin only in production
    """
    # Calculate stats
    total_sessions = len(chat_sessions)
    total_messages = sum(len(s["messages"]) for s in chat_sessions.values())
    
    # Get chatbot health
    chatbot = get_chatbot()
    health = chatbot.health_check()
    
    return {
        "total_sessions": total_sessions,
        "total_messages": total_messages,
        "avg_messages_per_session": total_messages / total_sessions if total_sessions > 0 else 0,
        "document_count": health["document_count"],
        "vector_store": health["vector_store"],
        "cost_savings": "100% - Using local LLM"
    }
