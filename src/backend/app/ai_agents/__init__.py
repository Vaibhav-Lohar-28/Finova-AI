"""
AI Agents Module for Finova
Multi-Agent AI System using FREE Local LLMs (Ollama)

No API costs - runs completely locally!
"""
from .local_llm import (
    LocalLLMManager,
    FinovaAIAgents,
    get_ai_agents,
    get_loan_advice,
    analyze_application_risk,
    ask_support,
)

__all__ = [
    "LocalLLMManager",
    "FinovaAIAgents", 
    "get_ai_agents",
    "get_loan_advice",
    "analyze_application_risk",
    "ask_support",
]
