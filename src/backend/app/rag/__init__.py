"""
RAG (Retrieval Augmented Generation) Chatbot Module
Uses FREE local embeddings and OpenSearch vector database
"""
from .chatbot import RAGChatbot, get_chatbot
from .embeddings import LocalEmbeddingManager
from .documents import DocumentManager

__all__ = [
    "RAGChatbot",
    "get_chatbot",
    "LocalEmbeddingManager",
    "DocumentManager",
]
