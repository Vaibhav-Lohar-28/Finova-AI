"""
Local Embeddings Manager
Uses FREE Ollama embeddings - no API costs!
"""
import requests
import numpy as np
from typing import List
import logging

logger = logging.getLogger(__name__)


class LocalEmbeddingManager:
    """
    Manages local embeddings using Ollama
    FREE alternative to OpenAI/Anthropic embeddings
    """
    
    def __init__(self, model_name: str = "nomic-embed-text", base_url: str = "http://localhost:11434"):
        self.model_name = model_name
        self.base_url = base_url
        self.embeddings_url = f"{base_url}/api/embeddings"
    
    def embed_text(self, text: str) -> List[float]:
        """
        Generate embeddings for a single text
        Uses local Ollama - completely FREE!
        """
        try:
            response = requests.post(
                self.embeddings_url,
                json={
                    "model": self.model_name,
                    "prompt": text
                }
            )
            response.raise_for_status()
            result = response.json()
            return result["embedding"]
        except Exception as e:
            logger.error(f"Embedding generation failed: {e}")
            raise
    
    def embed_documents(self, texts: List[str]) -> List[List[float]]:
        """Generate embeddings for multiple documents"""
        embeddings = []
        for i, text in enumerate(texts):
            try:
                embedding = self.embed_text(text)
                embeddings.append(embedding)
                logger.info(f"Embedded document {i+1}/{len(texts)}")
            except Exception as e:
                logger.error(f"Failed to embed document {i}: {e}")
                # Add zero embedding as fallback
                embeddings.append([0.0] * 768)  # nomic-embed-text dimension
        return embeddings
    
    def similarity_search(self, query: str, documents: List[dict], top_k: int = 5) -> List[dict]:
        """
        Perform similarity search between query and documents
        Returns top_k most relevant documents
        """
        query_embedding = self.embed_text(query)
        
        # Calculate cosine similarity
        scored_docs = []
        for doc in documents:
            if "embedding" in doc:
                similarity = self._cosine_similarity(query_embedding, doc["embedding"])
                scored_docs.append({**doc, "score": similarity})
        
        # Sort by similarity score
        scored_docs.sort(key=lambda x: x["score"], reverse=True)
        return scored_docs[:top_k]
    
    def _cosine_similarity(self, a: List[float], b: List[float]) -> float:
        """Calculate cosine similarity between two vectors"""
        a_array = np.array(a)
        b_array = np.array(b)
        return np.dot(a_array, b_array) / (np.linalg.norm(a_array) * np.linalg.norm(b_array))
    
    def health_check(self) -> dict:
        """Check if embedding service is healthy"""
        try:
            # Try to generate a test embedding
            test_embedding = self.embed_text("test")
            return {
                "status": "healthy",
                "model": self.model_name,
                "embedding_dimension": len(test_embedding),
                "cost": "FREE - Local Ollama"
            }
        except Exception as e:
            return {
                "status": "unhealthy",
                "error": str(e),
                "message": "Make sure Ollama is running with nomic-embed-text model"
            }


# Alternative: Sentence Transformers (if Ollama embeddings not available)
class SentenceTransformerEmbeddings:
    """
    Fallback embeddings using sentence-transformers
    Also FREE and local!
    """
    
    def __init__(self, model_name: str = "all-MiniLM-L6-v2"):
        self.model_name = model_name
        self.model = None
        self._load_model()
    
    def _load_model(self):
        """Lazy load the model"""
        if self.model is None:
            try:
                from sentence_transformers import SentenceTransformer
                self.model = SentenceTransformer(self.model_name)
                logger.info(f"Loaded sentence-transformer model: {self.model_name}")
            except ImportError:
                logger.error("sentence-transformers not installed. Run: pip install sentence-transformers")
                raise
    
    def embed_text(self, text: str) -> List[float]:
        """Generate embeddings for text"""
        embedding = self.model.encode(text)
        return embedding.tolist()
    
    def embed_documents(self, texts: List[str]) -> List[List[float]]:
        """Generate embeddings for multiple documents"""
        embeddings = self.model.encode(texts)
        return embeddings.tolist()


# Factory function
def get_embedding_manager(use_ollama: bool = True) -> LocalEmbeddingManager:
    """Get appropriate embedding manager"""
    if use_ollama:
        return LocalEmbeddingManager()
    else:
        return SentenceTransformerEmbeddings()
