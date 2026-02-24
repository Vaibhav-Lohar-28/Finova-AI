# 🆓 FREE AI Setup Guide - No API Costs!

This guide shows you how to run the Multi-Agent AI system **completely FREE** using local LLMs via Ollama.

## 💰 Why Local LLMs?

| Feature | OpenAI API | Local LLM (Ollama) |
|---------|-----------|-------------------|
| **Cost** | $$$ Pay per token | **FREE Forever** |
| **Privacy** | Data sent to cloud | **100% Private** |
| **Latency** | Network dependent | **Local = Fast** |
| **Offline** | ❌ Needs internet | **✅ Works offline** |

---

## 🚀 Quick Setup (5 minutes)

### Step 1: Install Ollama

**Windows:**
```powershell
# Using winget
winget install Ollama.Ollama

# Or download from: https://ollama.ai/download
```

**Mac:**
```bash
brew install ollama
```

**Linux:**
```bash
curl -fsSL https://ollama.ai/install.sh | sh
```

### Step 2: Start Ollama Server

```bash
# Start the server (keep this running)
ollama serve
```

### Step 3: Download Models

```bash
# Recommended models (choose one or all)

# Mistral - Best balance (RECOMMENDED)
ollama pull mistral

# Llama 2 - Good general purpose
ollama pull llama2

# CodeLlama - Better for logic/analysis
ollama pull codellama

# Neural Chat - Good conversational skills
ollama pull neural-chat
```

**Model Sizes:**
- Mistral: ~4GB
- Llama 2: ~3.8GB
- CodeLlama: ~3.8GB

> 💡 **Tip:** Start with Mistral - it gives best results for our use case.

---

## ⚙️ Configuration

### Option 1: Default (No Config Needed)

By default, our app connects to Ollama at `http://localhost:11434`

### Option 2: Custom URL (if needed)

If running Ollama on different machine/port, set env variable:

```bash
# Windows
set OLLAMA_BASE_URL=http://your-server:11434

# Linux/Mac
export OLLAMA_BASE_URL=http://your-server:11434
```

---

## 🧪 Testing

### Test Ollama is Working

```bash
# In terminal
curl http://localhost:11434/api/tags

# Should list your downloaded models
```

### Test AI Agents API

```bash
# Start your FastAPI backend
python src/backend/startup.py

# Check agents health
curl http://localhost:8000/api/v1/agents/health

# Expected response:
{
  "status": "healthy",
  "llm_type": "local (ollama)",
  "model": "mistral",
  "cost": "FREE - Using local LLM"
}
```

---

## 🤖 Available AI Agents

### 1. Loan Advisor Agent
```bash
curl -X POST http://localhost:8000/api/v1/agents/loan-advice \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "annual_income": 1500000,
    "employment_type": "Salaried",
    "credit_score": 742,
    "purpose": "Home renovation",
    "loan_amount": 500000
  }'
```

### 2. Risk Analyst Agent
```bash
curl -X POST http://localhost:8000/api/v1/agents/risk-analysis \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "applicant_name": "John Doe",
    "annual_income": 1500000,
    "employment_type": "Salaried",
    "employment_length": 5,
    "loan_amount": 500000,
    "loan_purpose": "Home renovation",
    "credit_score": 742,
    "existing_debt": 200000,
    "dti_ratio": 0.25
  }'
```

### 3. Customer Support Agent
```bash
curl -X POST http://localhost:8000/api/v1/agents/support \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "query": "What is the EMI for a 5 lakh personal loan?"
  }'
```

### 4. Multi-Agent Collaborative Review
```bash
curl -X POST http://localhost:8000/api/v1/agents/collaborative-review \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "application_data": {
      "applicant_name": "John Doe",
      "annual_income": 1500000,
      "loan_amount": 500000,
      "credit_score": 742
    }
  }'
```

---

## 🎮 Frontend Integration

Add to your frontend to show "AI Powered" badge:

```tsx
// Show FREE AI badge
<span className="px-2 py-1 bg-emerald-500/20 text-emerald-400 text-xs rounded-full">
  🆓 FREE AI
</span>
```

---

## 🔧 Troubleshooting

### Issue: "Connection refused" error

**Solution:**
```bash
# Make sure Ollama is running
ollama serve

# Or start Ollama service
# Windows: Ollama should be running in system tray
# Mac/Linux: ollama serve
```

### Issue: "Model not found" error

**Solution:**
```bash
# Download the model first
ollama pull mistral

# Verify installation
ollama list
```

### Issue: Slow responses

**Solutions:**
1. Use smaller model: `ollama pull tinyllama` (1GB only)
2. Close other applications
3. Use GPU if available (Ollama auto-detects)

### Issue: Out of memory

**Solutions:**
```bash
# Use smaller quantized models
ollama pull mistral:7b-q4_0

# Or use TinyLlama (smallest)
ollama pull tinyllama
```

---

## 📊 Model Comparison

| Model | Size | Speed | Quality | Best For |
|-------|------|-------|---------|----------|
| **Mistral** | 4GB | ⭐⭐⭐⭐ | ⭐⭐⭐⭐⭐ | **Recommended** |
| Llama 2 | 3.8GB | ⭐⭐⭐⭐ | ⭐⭐⭐⭐ | General tasks |
| CodeLlama | 3.8GB | ⭐⭐⭐⭐ | ⭐⭐⭐⭐ | Analysis/Logic |
| Neural Chat | 4GB | ⭐⭐⭐⭐ | ⭐⭐⭐⭐ | Conversations |
| TinyLlama | 1GB | ⭐⭐⭐⭐⭐ | ⭐⭐⭐ | Low-end systems |

---

## 💡 Pro Tips

### 1. Keep Models Cached
Once downloaded, models stay on disk. No re-download needed.

### 2. Pre-load Model
```bash
# Keep model loaded in memory for instant responses
ollama run mistral

# Keep running in background
```

### 3. Use GPU Acceleration
Ollama automatically uses GPU if available (CUDA for NVIDIA, Metal for Mac).

### 4. Multiple Models
You can have multiple models downloaded and switch between them:

```python
# In code, change model
llm_manager = LocalLLMManager(model_name="codellama")
```

---

## 🔒 Privacy Benefits

✅ **Your data NEVER leaves your computer**
✅ **No API keys to manage**
✅ **No rate limits**
✅ **No usage tracking**
✅ **Completely offline capable**

---

## 🚀 Advanced: Custom Models

Want to fine-tune for your specific use case?

```bash
# Create custom Modelfile
cat > Modelfile << EOF
FROM mistral
PARAMETER temperature 0.5
SYSTEM """You are a specialized loan advisor for Indian banking..."""
EOF

# Build custom model
ollama create finova-advisor -f Modelfile

# Use it
ollama run finova-advisor
```

---

## 📚 Resources

- [Ollama Documentation](https://github.com/ollama/ollama)
- [CrewAI Documentation](https://docs.crewai.com)
- [LangChain Ollama Integration](https://python.langchain.com/docs/integrations/llms/ollama)

---

## ✅ Checklist

- [ ] Ollama installed
- [ ] At least one model downloaded (mistral recommended)
- [ ] Ollama server running (`ollama serve`)
- [ ] Backend can connect (`/api/v1/agents/health` returns healthy)
- [ ] Tested at least one agent endpoint

**You're all set! Enjoy FREE AI! 🎉**
