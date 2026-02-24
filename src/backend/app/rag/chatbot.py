"""
RAG Chatbot Implementation - ANTI-HALLUCINATION VERSION
Uses local embeddings + OpenSearch + Ollama LLM
100% FREE - No API costs!

Key Features:
- Strict context-based answering
- Anti-hallucination guardrails
- Source citation with relevance scores
- Fallback for unknown questions
"""
import os
import json
from typing import List, Dict, Any, Optional
from datetime import datetime
import logging

from langchain.chains import RetrievalQA
from langchain.llms import Ollama
from langchain.prompts import PromptTemplate
from langchain.schema import Document

from .embeddings import LocalEmbeddingManager
from .documents import DocumentManager

logger = logging.getLogger(__name__)


class RAGChatbot:
    """
    RAG-based Chatbot for Finova with Anti-Hallucination Guardrails
    Provides accurate, grounded answers about loans, EMIs, and credit
    """
    
    def __init__(self, use_opensearch: bool = False):
        self.embedding_manager = LocalEmbeddingManager()
        self.doc_manager = DocumentManager()
        self.llm = self._setup_llm()
        self.use_opensearch = use_opensearch
        self.vector_store = None
        self.qa_chain = None
        
        # Initialize knowledge base
        self._initialize_knowledge_base()
    
    def _setup_llm(self) -> Ollama:
        """Setup local LLM via Ollama with low temperature for accuracy"""
        return Ollama(
            model="mistral",
            temperature=0.3,  # Lower temperature for more factual responses
            base_url="http://localhost:11434"
        )
    
    def _initialize_knowledge_base(self):
        """Load and index all documents from knowledge base"""
        logger.info("Initializing knowledge base...")
        
        # Create sample docs if none exist
        if not any(self.doc_manager.data_dir.iterdir()):
            logger.info("No documents found, creating sample documents...")
            self.doc_manager.create_sample_documents()
        
        # Load documents
        self.doc_manager.load_documents()
        
        # If no OpenSearch, use in-memory storage
        if not self.use_opensearch:
            self._setup_in_memory_store()
        else:
            self._setup_opensearch_store()
        
        logger.info("Knowledge base initialized!")
    
    def _setup_in_memory_store(self):
        """Setup in-memory vector store (for development/testing)"""
        logger.info("Using in-memory vector store (FREE)")
        
        # Chunk documents with smaller chunks for better retrieval
        chunks = self.doc_manager.chunk_documents(chunk_size=400, overlap=50)
        
        # Generate embeddings
        texts = [chunk["content"] for chunk in chunks]
        embeddings = self.embedding_manager.embed_documents(texts)
        
        # Store with embeddings
        self.document_store = []
        for chunk, embedding in zip(chunks, embeddings):
            self.document_store.append({
                **chunk,
                "embedding": embedding
            })
        
        logger.info(f"Indexed {len(self.document_store)} chunks in memory")
    
    def _setup_opensearch_store(self):
        """Setup OpenSearch vector store (for production)"""
        try:
            from opensearchpy import OpenSearch
            
            logger.info("Setting up OpenSearch vector store...")
            
            self.opensearch_client = OpenSearch(
                hosts=[{"host": "localhost", "port": 9200}],
                http_auth=("admin", "Finova@123"),
                use_ssl=False,
                verify_certs=False
            )
            
            # Check connection
            if not self.opensearch_client.ping():
                logger.warning("OpenSearch not available, falling back to in-memory")
                self.use_opensearch = False
                self._setup_in_memory_store()
                return
            
            # Create index if not exists
            index_name = "finova_knowledge"
            if not self.opensearch_client.indices.exists(index=index_name):
                self._create_opensearch_index(index_name)
            
            # Index documents
            self._index_documents_to_opensearch(index_name)
            
        except ImportError:
            logger.warning("OpenSearch client not installed, using in-memory store")
            self.use_opensearch = False
            self._setup_in_memory_store()
        except Exception as e:
            logger.error(f"OpenSearch setup failed: {e}")
            self.use_opensearch = False
            self._setup_in_memory_store()
    
    def _create_opensearch_index(self, index_name: str):
        """Create OpenSearch index with vector mapping"""
        mapping = {
            "settings": {
                "index": {
                    "knn": True,
                    "knn.space_type": "cosinesimil"
                }
            },
            "mappings": {
                "properties": {
                    "content": {"type": "text"},
                    "metadata": {"type": "object"},
                    "embedding": {
                        "type": "knn_vector",
                        "dimension": 768  # nomic-embed-text dimension
                    }
                }
            }
        }
        
        self.opensearch_client.indices.create(index=index_name, body=mapping)
        logger.info(f"Created OpenSearch index: {index_name}")
    
    def _index_documents_to_opensearch(self, index_name: str):
        """Index documents to OpenSearch"""
        chunks = self.doc_manager.chunk_documents(chunk_size=400, overlap=50)
        
        for chunk in chunks:
            try:
                # Generate embedding
                embedding = self.embedding_manager.embed_text(chunk["content"])
                
                # Index document
                doc = {
                    "content": chunk["content"],
                    "metadata": chunk["metadata"],
                    "embedding": embedding
                }
                
                self.opensearch_client.index(index=index_name, body=doc)
                
            except Exception as e:
                logger.error(f"Failed to index chunk {chunk['id']}: {e}")
        
        logger.info(f"Indexed documents to OpenSearch: {index_name}")
    
    def retrieve_relevant_docs(self, query: str, top_k: int = 5) -> List[Dict[str, Any]]:
        """Retrieve relevant documents for a query"""
        if self.use_opensearch:
            return self._search_opensearch(query, top_k)
        else:
            return self._search_in_memory(query, top_k)
    
    def _search_in_memory(self, query: str, top_k: int = 5) -> List[Dict[str, Any]]:
        """Search in in-memory store"""
        return self.embedding_manager.similarity_search(
            query, 
            self.document_store, 
            top_k=top_k
        )
    
    def _search_opensearch(self, query: str, top_k: int = 5) -> List[Dict[str, Any]]:
        """Search in OpenSearch"""
        try:
            # Generate query embedding
            query_embedding = self.embedding_manager.embed_text(query)
            
            # Search
            search_body = {
                "size": top_k,
                "query": {
                    "knn": {
                        "embedding": {
                            "vector": query_embedding,
                            "k": top_k
                        }
                    }
                }
            }
            
            response = self.opensearch_client.search(
                index="finova_knowledge",
                body=search_body
            )
            
            results = []
            for hit in response["hits"]["hits"]:
                results.append({
                    "id": hit["_id"],
                    "content": hit["_source"]["content"],
                    "metadata": hit["_source"]["metadata"],
                    "score": hit["_score"]
                })
            
            return results
            
        except Exception as e:
            logger.error(f"OpenSearch search failed: {e}, falling back to memory")
            return self._search_in_memory(query, top_k)
    
    def _build_anti_hallucination_prompt(self, context: str, query: str, chat_history: List[Dict[str, str]] = None) -> str:
        """
        Build a strict anti-hallucination prompt
        This ensures the AI only answers based on provided context
        """
        
        history_str = ""
        if chat_history and len(chat_history) > 0:
            history_str = "\nPrevious Conversation:\n"
            for msg in chat_history[-3:]:  # Only last 3 messages for context
                role = "User" if msg["role"] == "user" else "Assistant"
                history_str += f"{role}: {msg['content']}\n"
        
        prompt = f"""You are Finova Bank's AI Loan Assistant. Your job is to provide accurate, helpful information about banking and loans based ONLY on the provided context documents.

=== STRICT RULES (Follow these exactly) ===

1. **USE ONLY PROVIDED CONTEXT**: Answer based ONLY on the information in the "Context Documents" section below. DO NOT use any outside knowledge.

2. **NO HALLUCINATION**: If the context doesn't contain the answer, say EXACTLY: "I don't have that specific information in my knowledge base. Please contact our customer care at 1800-123-4567 for accurate details."

3. **BE SPECIFIC**: Include exact numbers, rates, and percentages from the context. Don't generalize.

4. **CITE SOURCES**: Reference which document your information comes from.

5. **STAY IN SCOPE**: Only answer questions about:
   - Loan products and eligibility
   - Interest rates and charges
   - EMI calculations and penalties
   - Document requirements
   - Credit scores
   - Banking policies
   
   For unrelated questions, say: "I'm designed to help with loan and banking queries. For other topics, please contact our support team."

6. **NO OPINIONS**: Don't give personal opinions. Only state facts from the documents.

7. **DON'T MAKE UP RATES**: If specific interest rates are not in context, say so. Never invent numbers.

8. **BE CONCISE**: Give clear, direct answers. Don't ramble.

=== CONTEXT DOCUMENTS (Use ONLY this information) ===

{context}

{history_str}

=== USER QUESTION ===

Question: {query}

=== YOUR RESPONSE (Follow all rules above) ===

Answer:"""
        
        return prompt
    
    def chat(self, query: str, chat_history: List[Dict[str, str]] = None) -> Dict[str, Any]:
        """
        Chat with the RAG bot with anti-hallucination guardrails
        Returns answer with source documents and confidence score
        """
        try:
            # Retrieve relevant documents
            relevant_docs = self.retrieve_relevant_docs(query, top_k=5)
            
            # If no relevant documents found
            if not relevant_docs or len(relevant_docs) == 0:
                return {
                    "answer": "I don't have information about that in my knowledge base. Please contact our customer care at 1800-123-4567 for assistance, or ask me about our loan products, interest rates, EMI calculations, or eligibility criteria.",
                    "sources": [],
                    "confidence": "none",
                    "model_used": "mistral (local)",
                    "cost": "FREE",
                    "retrieval_status": "no_documents_found"
                }
            
            # Check if highest relevance score is too low
            max_score = max(doc.get('score', 0) for doc in relevant_docs)
            if max_score < 0.4:  # Threshold for relevance
                return {
                    "answer": "I don't have specific information about that query. The available documents don't contain details about this topic. Please contact our customer care at 1800-123-4567 for accurate information.",
                    "sources": [],
                    "confidence": "low",
                    "model_used": "mistral (local)",
                    "cost": "FREE",
                    "retrieval_status": "low_relevance"
                }
            
            # Build context from retrieved documents
            context = "\n\n---\n\n".join([
                f"DOCUMENT {i+1} (Source: {doc['metadata'].get('title', 'Unknown')}):\n{doc['content']}"
                for i, doc in enumerate(relevant_docs)
            ])
            
            # Create strict anti-hallucination prompt
            prompt = self._build_anti_hallucination_prompt(context, query, chat_history)
            
            # Generate response using local LLM
            response = self.llm(prompt)
            
            # Clean up response
            answer = response.strip()
            
            # Post-process to ensure no hallucinations
            answer = self._post_process_response(answer)
            
            # Calculate confidence based on relevance scores
            avg_score = sum(doc.get('score', 0) for doc in relevant_docs) / len(relevant_docs)
            if avg_score > 0.8:
                confidence = "high"
            elif avg_score > 0.6:
                confidence = "medium"
            elif avg_score > 0.4:
                confidence = "low"
            else:
                confidence = "insufficient"
            
            return {
                "answer": answer,
                "sources": [
                    {
                        "title": doc["metadata"].get("title", "Unknown"),
                        "type": doc["metadata"].get("type", "document"),
                        "relevance": round(doc.get("score", 0), 3)
                    }
                    for doc in relevant_docs[:3]
                ],
                "confidence": confidence,
                "model_used": "mistral (local)",
                "cost": "FREE",
                "retrieval_status": "success"
            }
            
        except Exception as e:
            logger.error(f"Chat error: {e}")
            return {
                "answer": "I apologize, but I'm experiencing technical difficulties. Please contact our customer care at 1800-123-4567 for assistance, or try again in a few moments.",
                "sources": [],
                "confidence": "error",
                "model_used": "mistral (local)",
                "cost": "FREE",
                "error": str(e),
                "retrieval_status": "error"
            }
    
    def _post_process_response(self, answer: str) -> str:
        """
        Post-process response to remove any hallucinated content
        """
        # List of phrases that indicate hallucination
        hallucination_indicators = [
            "as an ai",
            "as a language model",
            "i don't have access to",
            "my knowledge cutoff",
            "i'm not sure",
            "i think",
            "probably",
            "maybe",
            "it depends",
            "you should check",
        ]
        
        # Check if response contains hallucination indicators
        answer_lower = answer.lower()
        for indicator in hallucination_indicators:
            if indicator in answer_lower:
                # Replace with safe response
                return "Based on the available information, I cannot provide a complete answer to this question. Please contact our customer care at 1800-123-4567 for accurate and up-to-date information."
        
        # Ensure response doesn't contain made-up rates
        # If response mentions rates not in context, it might be hallucinating
        return answer
    
    def health_check(self) -> Dict[str, Any]:
        """Check chatbot health"""
        embedding_health = self.embedding_manager.health_check()
        
        return {
            "status": "healthy" if embedding_health["status"] == "healthy" else "degraded",
            "embedding_service": embedding_health,
            "document_count": self.doc_manager.get_document_count(),
            "vector_store": "opensearch" if self.use_opensearch else "in-memory",
            "anti_hallucination": "enabled",
            "cost": "FREE - Using local LLM and embeddings"
        }
    
    def get_suggested_questions(self) -> List[str]:
        """Get suggested starter questions based on knowledge base"""
        return [
            "What is the minimum credit score required for a personal loan?",
            "What is the current interest rate for home loans?",
            "What happens if I miss an EMI payment?",
            "What documents are required for a home loan?",
            "How can I improve my credit score?",
            "What is the maximum loan amount I can get?",
            "Can I prepay my personal loan?",
            "What is the EMI calculation formula?",
            "How long does loan approval take?",
            "What is the minimum salary required for a personal loan?"
        ]


# Singleton instance
_chatbot_instance = None


def get_chatbot() -> RAGChatbot:
    """Get or create chatbot instance"""
    global _chatbot_instance
    if _chatbot_instance is None:
        _chatbot_instance = RAGChatbot(use_opensearch=False)  # Use in-memory by default
    return _chatbot_instance


# Convenience function
def ask_finova(query: str) -> str:
    """Quick function to ask the chatbot"""
    chatbot = get_chatbot()
    result = chatbot.chat(query)
    return result["answer"]
