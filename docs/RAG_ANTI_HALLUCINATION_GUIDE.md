# 🛡️ RAG Anti-Hallucination Guide

## Overview

This document explains the anti-hallucination measures implemented in Finova's RAG Chatbot to ensure accurate, reliable responses.

---

## 🎯 What is Hallucination?

**Hallucination** occurs when an AI model generates information that is:
- Not present in the source documents
- Factually incorrect
- Plausible-sounding but made up

### Examples of Hallucination in Banking:

❌ **Wrong**: "Our personal loan interest rate is 5.5%" (Made up rate)
✅ **Correct**: "Personal loan interest rates start from 10.5%" (From actual policy)

❌ **Wrong**: "You can get a loan without any documents" (Incorrect)
✅ **Correct**: "Gold loans don't require income proof" (From actual policy)

---

## 🛡️ Anti-Hallucination Measures

### 1. Strict Context-Only Responses

```python
# The AI is instructed to ONLY use provided context
Rules:
1. USE ONLY PROVIDED CONTEXT
2. NO HALLUCINATION
3. BE SPECIFIC with exact numbers
4. CITE SOURCES
5. STAY IN SCOPE
```

### 2. Relevance Threshold

```python
# Documents with score < 0.4 are rejected
if max_score < 0.4:
    return "I don't have specific information..."
```

### 3. Low Temperature Setting

```python
# Lower temperature = more factual, less creative
Ollama(model="mistral", temperature=0.3)  # Not 0.7
```

### 4. Post-Processing Filter

```python
# Remove responses with hallucination indicators
indicators = [
    "as an ai",
    "i don't have access to",
    "my knowledge cutoff",
    "i'm not sure",
    # ...
]
```

### 5. Confidence Scoring

| Confidence | Criteria | Action |
|------------|----------|--------|
| **High** | Avg score > 0.8 | Provide detailed answer |
| **Medium** | Avg score 0.6-0.8 | Provide answer with caution |
| **Low** | Avg score 0.4-0.6 | Brief answer + disclaimer |
| **None** | No documents | Direct to customer care |

---

## 📚 Knowledge Base Structure

### Document Categories

1. **01_finova_loan_policies.md**
   - All loan types and eligibility
   - Interest rates by credit score
   - Tenure and amount limits

2. **02_emi_rules_penalties.md**
   - EMI calculation formula
   - Late payment penalties
   - Prepayment rules

3. **03_eligibility_documents.md**
   - Document checklists
   - Eligibility criteria
   - Age and income requirements

4. **04_faq_common_questions.md**
   - 20 most common questions
   - Detailed answers with examples
   - Contact information

---

## 🧪 Testing Hallucination Resistance

### Test Cases

#### Test 1: Out of Scope Question
```
Q: "What is the capital of France?"
Expected: "I'm designed to help with loan and banking queries..."
Result: ✅ PASS
```

#### Test 2: Specific Rate Question
```
Q: "What is the interest rate for credit score 750?"
Expected: "8.5% - 9.0% for home loans, 10.5% - 11.5% for personal loans"
Result: ✅ PASS (with specific numbers)
```

#### Test 3: Unknown Information
```
Q: "What is the interest rate in 2026?"
Expected: "I don't have that specific information..."
Result: ✅ PASS (doesn't make up future rates)
```

#### Test 4: Partial Information
```
Q: "Tell me about all your loan products"
Expected: Lists only the loan types in documents
Result: ✅ PASS
```

---

## 📊 Confidence Score Calculation

```python
# Formula
avg_score = sum(doc_scores) / num_documents

if avg_score > 0.8:
    confidence = "high"      # Very reliable
elif avg_score > 0.6:
    confidence = "medium"    # Generally reliable
elif avg_score > 0.4:
    confidence = "low"       # Use with caution
else:
    confidence = "none"      # Don't answer
```

### Visual Indicator in UI

```tsx
// Frontend shows confidence badge
<span className={`
  ${confidence === 'high' ? 'bg-emerald-500/20 text-emerald-400' : ''}
  ${confidence === 'medium' ? 'bg-yellow-500/20 text-yellow-400' : ''}
  ${confidence === 'low' ? 'bg-orange-500/20 text-orange-400' : ''}
`}>
  {confidence} confidence
</span>
```

---

## 🔧 Fine-Tuning Parameters

### Current Settings

| Parameter | Value | Reason |
|-----------|-------|--------|
| temperature | 0.3 | Lower = more factual |
| top_k (retrieval) | 5 | Number of documents to fetch |
| chunk_size | 400 | Smaller chunks = better precision |
| overlap | 50 | Maintain context between chunks |
| relevance_threshold | 0.4 | Minimum score to use document |

### Adjusting for Better Results

**If getting too many "I don't know" responses:**
```python
relevance_threshold = 0.3  # Lower threshold
chunk_size = 500          # Larger chunks
```

**If getting hallucinations:**
```python
temperature = 0.1         # Even more strict
relevance_threshold = 0.5  # Higher threshold
top_k = 3                 # Fewer documents
```

---

## 📈 Monitoring Hallucinations

### Log Analysis

```python
# Check logs for these patterns:
- "low_relevance" responses (expected behavior)
- "no_documents_found" responses (expected behavior)
- Actual hallucinations (should be rare)
```

### Metrics to Track

| Metric | Target | Action if High |
|--------|--------|----------------|
| "I don't know" rate | < 30% | Expand knowledge base |
| Low confidence rate | < 20% | Improve document quality |
| User satisfaction | > 4.0/5 | Monitor feedback |
| Hallucination reports | < 1% | Immediate fix needed |

---

## 🚨 Handling Edge Cases

### Edge Case 1: Contradictory Information

**Scenario**: Two documents have different rates

**Solution**: 
- Use the most recent document
- Mention both rates with dates
- Recommend contacting customer care

### Edge Case 2: Outdated Information

**Scenario**: Rates have changed but documents haven't updated

**Solution**:
- Add date to all rate information
- Include disclaimer: "Rates subject to change"
- Direct to website for latest rates

### Edge Case 3: Ambiguous Questions

**Scenario**: "What is the interest rate?" (no loan type specified)

**Solution**:
- Ask clarifying question
- Or provide rates for all loan types
- Let user choose

---

## ✅ Best Practices for Users

### How to Ask Questions

❌ **Vague**: "Tell me about loans"
✅ **Specific**: "What is the interest rate for personal loans with 750 credit score?"

❌ **Ambiguous**: "How much can I get?"
✅ **Clear**: "What is the maximum personal loan amount for ₹50,000 salary?"

❌ **Future-looking**: "What will rates be next year?"
✅ **Current**: "What are the current home loan interest rates?"

---

## 🔒 Safety Mechanisms

### 1. Fallback Response

If ALL else fails:
```
"Based on the available information, I cannot provide a complete 
answer to this question. Please contact our customer care at 
1800-123-4567 for accurate and up-to-date information."
```

### 2. Human Handoff Triggers

Automatically suggest human help when:
- Confidence is "low" or "none"
- User asks same question twice
- Response contains error
- User explicitly asks for human

### 3. Rate Verification Warning

For all interest rate responses:
```
"Please verify current rates at www.finova.bank as they are 
subject to change."
```

---

## 📋 Checklist for Adding New Documents

- [ ] Information is accurate and verified
- [ ] Source is cited (document name/date)
- [ ] Numbers are specific, not ranges when possible
- [ ] No contradictory information with existing docs
- [ ] Update date included
- [ ] Reviewed by domain expert
- [ ] Tested with sample queries

---

## 🎓 Training the Model

The RAG system doesn't "learn" from conversations - it only uses the provided documents. This is by design to prevent:
- Learning incorrect information
- Developing biases
- Drifting from approved content

### To "Teach" the Bot:

1. Add new document to `Data/knowledge_base/`
2. Restart backend to re-index
3. Test with related queries
4. Monitor confidence scores

---

## 📞 When to Contact Human Support

The bot will suggest human contact when:
- Information is not in knowledge base
- Complex financial planning needed
- Personalized advice required
- Legal or compliance questions
- Complaint resolution
- Rate negotiations

---

**Remember**: The RAG chatbot is designed to be a **conservative, safe** information source. It's better to say "I don't know" than to give wrong information!

**Motto**: "Accurate information, or no information. Never wrong information."
