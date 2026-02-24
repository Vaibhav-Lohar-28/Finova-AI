# 🤖 RAG Chatbot Setup Guide

Complete guide for setting up the **FREE** RAG (Retrieval Augmented Generation) Chatbot.

---

## 📋 What is RAG?

**RAG = Retrieval Augmented Generation**

```
User Query → Retrieve Relevant Docs → Add to Prompt → LLM generates answer
```

**Benefits:**
- ✅ Accurate answers based on YOUR documents
- ✅ No hallucinations (answers are grounded in facts)
- ✅ Cites sources automatically
- ✅ 100% FREE using local models

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    User Query                               │
└────────────────────┬────────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────────┐
│              Embedding Model (Ollama)                       │
│              nomic-embed-text (FREE)                        │
└────────────────────┬────────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────────┐
│              Vector Database                                │
│    ┌─────────────────┐  ┌─────────────────┐                │
│    │  OpenSearch     │  │  In-Memory      │                │
│    │  (Production)   │  │  (Development)  │                │
│    └─────────────────┘  └─────────────────┘                │
└────────────────────┬────────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────────┐
│              Similarity Search                              │
│         Find top 5 relevant documents                       │
└────────────────────┬────────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────────┐
│              Context + Query → Local LLM (Mistral)          │
│                    Generate Answer                          │
└─────────────────────────────────────────────────────────────┘
```

---

## 🚀 Quick Setup

### Step 1: Install Ollama Embeddings Model

```bash
# Pull the embedding model (FREE)
ollama pull nomic-embed-text

# Also ensure you have the LLM
ollama pull mistral
```

### Step 2: Start Services

```bash
# Terminal 1: Start Ollama
ollama serve

# Terminal 2: Start OpenSearch (optional, for production)
docker-compose up -d opensearch

# Terminal 3: Start Backend
cd src/backend
python startup.py
```

### Step 3: Test the Chatbot

```bash
# Health check
curl http://localhost:8000/api/v1/chatbot/health

# Test chat
curl -X POST http://localhost:8000/api/v1/chatbot/chat \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "message": "What are the interest rates for personal loans?"
  }'
```

---

## 📚 Knowledge Base

### Default Documents

The chatbot comes with pre-loaded knowledge:

| Document | Content |
|----------|---------|
| `loan_faq.md` | Personal, Home, Car, Education loan info |
| `emi_guide.md` | EMI calculation, penalties, prepayment |
| `credit_guide.md` | Credit scores, factors, improvement tips |

### Location
```
Data/knowledge_base/
├── loan_faq.md
├── emi_guide.md
└── credit_guide.md
```

### Adding Custom Documents

Simply add `.md`, `.txt`, or `.json` files to `Data/knowledge_base/`:

```bash
# Create new document
cat > Data/knowledge_base/custom_policies.md << 'EOF'
# Custom Loan Policies

## Special Schemes
- Women entrepreneurs: 0.5% discount on rates
- Green home loans: 8.0% fixed for 5 years
EOF
```

Restart the backend to index new documents.

---

## 🔌 API Endpoints

### Public Endpoints (No Auth)

```
GET  /api/v1/chatbot/health          → Check chatbot status
POST /api/v1/chatbot/chat/public     → Anonymous chat (limited)
```

### Protected Endpoints (Require Auth)

```
POST /api/v1/chatbot/chat            → Chat with AI
GET  /api/v1/chatbot/suggestions     → Get suggested questions
GET  /api/v1/chatbot/sessions        → List chat sessions
GET  /api/v1/chatbot/history/{id}    → Get session history
DELETE /api/v1/chatbot/sessions/{id} → Delete session
POST /api/v1/chatbot/feedback        → Submit feedback
GET  /api/v1/chatbot/stats           → Usage statistics
```

---

## 💻 Frontend Usage

### Access Chat Interface

1. Login to dashboard
2. Click **"AI Chat"** in sidebar
3. Start asking questions!

### Features

- 💬 Real-time chat interface
- 📚 Source citations with relevance scores
- 🎯 Confidence indicators
- 👍👎 Feedback buttons
- 💡 Suggested questions
- 🆓 "FREE" badge (no API costs!)

---

## ⚙️ Configuration

### Environment Variables

```bash
# .env file

# Ollama URL (default: http://localhost:11434)
OLLAMA_BASE_URL=http://localhost:11434

# Vector store type (memory/opensearch)
VECTOR_STORE_TYPE=memory

# Embedding model
EMBEDDING_MODEL=nomic-embed-text

# LLM model
LLM_MODEL=mistral
```

### Switching to OpenSearch (Production)

```python
# In app/rag/chatbot.py, set:
chatbot = RAGChatbot(use_opensearch=True)
```

Requirements:
```bash
pip install opensearch-py
```

---

## 🧪 Testing

### Unit Test

```python
from app.rag.chatbot import ask_finova

# Simple query
answer = ask_finova("What is EMI?")
print(answer)
```

### Load Test

```bash
# Test multiple concurrent requests
for i in {1..10}; do
  curl -X POST http://localhost:8000/api/v1/chatbot/chat \
    -H "Authorization: Bearer TOKEN" \
    -d '{"message": "Test query"}' &
done
wait
```

---

## 📊 Monitoring

### Health Check Response

```json
{
  "status": "healthy",
  "embedding_service": {
    "status": "healthy",
    "model": "nomic-embed-text",
    "embedding_dimension": 768,
    "cost": "FREE - Local Ollama"
  },
  "document_count": 15,
  "vector_store": "in-memory",
  "cost": "FREE - Using local LLM and embeddings"
}
```

### Chat Response Format

```json
{
  "success": true,
  "answer": "Personal loan interest rates start from 10.5%...",
  "sources": [
    {
      "title": "Personal Loan FAQ",
      "type": "documentation",
      "relevance": 0.95
    }
  ],
  "confidence": "high",
  "model_used": "mistral (local)",
  "cost": "FREE",
  "timestamp": "2024-01-20T10:30:00Z"
}
```

---

## 💰 Cost Comparison

| Component | OpenAI/Cloud | Our Solution | Savings |
|-----------|--------------|--------------|---------|
| Embeddings | $0.0001/1K tokens | **FREE** | 100% |
| LLM API | $0.002/1K tokens | **FREE** | 100% |
| Vector DB | $20-100/month | **FREE** | 100% |
| **Monthly Cost** | **$50-500** | **$0** | **100%** |

---

## 🔧 Troubleshooting

### Issue: "Model not found" error

**Solution:**
```bash
# Download required models
ollama pull nomic-embed-text
ollama pull mistral
```

### Issue: "Connection refused" to Ollama

**Solution:**
```bash
# Ensure Ollama is running
ollama serve

# Check if accessible
curl http://localhost:11434/api/tags
```

### Issue: Slow responses

**Solutions:**
1. Use smaller chunks: `chunk_size=300`
2. Reduce retrieved docs: `top_k=3`
3. Use faster model: `ollama pull tinyllama`
4. Enable GPU acceleration

### Issue: Inaccurate answers

**Solutions:**
1. Add more specific documents
2. Increase chunk overlap: `overlap=100`
3. Adjust similarity threshold
4. Add more examples in prompts

---

## 🚀 Advanced Features

### Custom System Prompt

```python
# In chatbot.py, modify the prompt:

prompt = f"""You are Finova's specialized Loan Advisor AI...

Additional rules:
1. Always mention interest rates
2. Provide EMI calculations when relevant
3. Suggest next steps
4. Be empathetic to financial concerns

Context: {context}
Question: {query}
Answer:"""
```

### Hybrid Search (Keyword + Semantic)

```python
# Combine BM25 keyword search with vector similarity
results = hybrid_search(
    query,
    keyword_weight=0.3,
    vector_weight=0.7
)
```

### Chat History Memory

```python
# Maintain conversation context
chat_history = [
    {"role": "user", "content": "..."},
    {"role": "assistant", "content": "..."}
]

answer = chatbot.chat(query, chat_history)
```

---

## 📈 Performance Tips

### Optimize Embedding Generation

```python
# Batch process embeddings
embeddings = embedding_manager.embed_documents(texts)
```

### Cache Frequent Queries

```python
# Implement query cache (Redis)
@cache_result(ttl=3600)
def chat(query):
    return chatbot.chat(query)
```

### Pre-load Model

```bash
# Keep model in memory
ollama run mistral
```

---

## 🎯 Use Cases

### 1. Customer Self-Service
- 24/7 availability
- Instant answers
- Reduces support tickets

### 2. Loan Advisor Assistant
- Product recommendations
- Eligibility checks
- Interest rate comparisons

### 3. Employee Training
- New hire onboarding
- Policy explanations
- FAQ automation

### 4. Document Q&A
- Search across all policies
- Find specific clauses
- Compliance questions

---

## ✅ Checklist

- [ ] Ollama installed with `nomic-embed-text` and `mistral`
- [ ] Backend can connect to Ollama
- [ ] Documents present in `Data/knowledge_base/`
- [ ] API endpoints responding
- [ ] Frontend chat interface accessible
- [ ] Tested with sample queries
- [ ] Feedback system working

---

## 📚 Resources

- [LangChain RAG Tutorial](https://python.langchain.com/docs/use_cases/question_answering/)
- [Ollama Documentation](https://github.com/ollama/ollama)
- [OpenSearch Vector Search](https://opensearch.org/docs/latest/search-plugins/knn/)
- [nomic-embed-text Model](https://ollama.com/library/nomic-embed-text)

---

**Your FREE RAG Chatbot is ready! 🎉**
