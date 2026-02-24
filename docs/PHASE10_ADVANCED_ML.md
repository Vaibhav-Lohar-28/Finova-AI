# Phase 10: Advanced Machine Learning

This document describes the advanced ML features implemented in Finova: **Graph Neural Networks (GNN)**, **Federated Learning**, **Model Explainability**, and **A/B Testing**.

---

## 🏗️ Architecture Overview

```
┌─────────────────────────────────────────────────────────────────┐
│                    Advanced ML Module                           │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│  ┌──────────────────┐  ┌──────────────────┐                    │
│  │  GNN Fraud       │  │  Federated       │                    │
│  │  Detection       │  │  Learning        │                    │
│  │                  │  │                  │                    │
│  │ • Ring detection │  │ • FedAvg         │                    │
│  │ • Device sharing │  │ • FedProx        │                    │
│  │ • Velocity fraud │  │ • Privacy-pres   │                    │
│  └──────────────────┘  └──────────────────┘                    │
│                                                                 │
│  ┌──────────────────┐  ┌──────────────────┐                    │
│  │  Model Explain   │  │  A/B Testing     │                    │
│  │                  │  │                  │                    │
│  │ • SHAP values    │  │ • Split testing  │                    │
│  │ • Feature imp.   │  │ • Significance   │                    │
│  │ • Decision rules │  │ • Auto-winner    │                    │
│  └──────────────────┘  └──────────────────┘                    │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
```

---

## 1. 🔗 Graph Neural Network (GNN) Fraud Detection

### What is GNN Fraud Detection?

GNN analyzes relationships between loan applications to detect fraud rings, device sharing, and other suspicious patterns that traditional ML might miss.

### Fraud Patterns Detected

| Pattern | Description | Severity |
|---------|-------------|----------|
| **Shared Phone** | Multiple apps using same phone | High |
| **Shared Device** | Multiple apps from same device | High |
| **Shared IP** | Multiple apps from same IP | Medium |
| **Applicant Cluster** | Connected applications | High |
| **Velocity Fraud** | Rapid-fire applications | High |

### API Endpoints

```
POST /api/v1/advanced-ml/fraud-detection/analyze
GET  /api/v1/advanced-ml/fraud-detection/network/{id}
GET  /api/v1/advanced-ml/fraud-detection/health
```

### Example Usage

```python
import requests

# Analyze single application
response = requests.post(
    "http://localhost:8000/api/v1/advanced-ml/fraud-detection/analyze",
    headers={"Authorization": f"Bearer {token}"},
    json={
        "application_id": "APP123",
        "applicant_name": "John Doe",
        "phone": "9876543210",
        "email": "john@example.com",
        "device_fingerprint": "fp_abc123",
        "ip_address": "192.168.1.1"
    }
)

# Response
{
    "fraud_score": 0.75,
    "risk_level": "high",
    "fraud_detected": true,
    "patterns_detected": 2,
    "suspicious_patterns": [
        {
            "type": "shared_device",
            "severity": "high",
            "description": "3 applications sharing same device"
        }
    ],
    "recommendation": "Manual review required - High fraud indicators detected"
}
```

---

## 2. 🌐 Federated Learning

### What is Federated Learning?

Federated Learning enables multiple bank branches to collaboratively train ML models without sharing raw customer data. Only model updates (gradients) are shared.

### Benefits

- ✅ **Privacy**: Raw data never leaves the branch
- ✅ **Compliance**: Meets data protection regulations
- ✅ **Collaboration**: Better models from combined learning
- ✅ **Security**: Reduces data breach risks

### Aggregation Algorithms

| Algorithm | Description | Use Case |
|-----------|-------------|----------|
| **FedAvg** | Weighted average by samples | Standard FL |
| **FedProx** | Adds proximal term | Heterogeneous data |

### API Endpoints

```
POST /api/v1/advanced-ml/federated/register-client
GET  /api/v1/advanced-ml/federated/global-model
POST /api/v1/advanced-ml/federated/submit-update
GET  /api/v1/advanced-ml/federated/status
```

### Example Workflow

```python
# 1. Register branch
requests.post(".../federated/register-client", json={
    "client_id": "branch_mumbai",
    "client_name": "Mumbai Branch",
    "location": "Mumbai",
    "data_size": 50000
})

# 2. Get global model
model = requests.get(".../federated/global-model")

# 3. Train locally (pseudo-code)
local_model.train(local_data)

# 4. Submit update
requests.post(".../federated/submit-update", json={
    "client_id": "branch_mumbai",
    "metrics": {"accuracy": 0.85, "loss": 0.15},
    "num_samples": 5000
})
```

---

## 3. 🔍 Model Explainability

### Why Explainability Matters?

When a loan is rejected, applicants deserve to know **why**. Explainable AI builds trust and helps applicants improve their profiles.

### Explanation Methods

| Method | Description | Best For |
|--------|-------------|----------|
| **Feature Importance** | Which features drove the decision | Quick overview |
| **SHAP** | Shapley values for each feature | Detailed analysis |
| **Decision Rules** | Which rules were triggered | Compliance |

### API Endpoints

```
POST /api/v1/advanced-ml/explain/prediction
GET  /api/v1/advanced-ml/explain/credit-score/{score}
```

### Example Response

```json
{
  "prediction": 0,
  "confidence": 0.75,
  "method_used": "feature_importance",
  "summary": "Loan application was rejected with 75% confidence...",
  "top_features": [
    {
      "feature": "credit_score",
      "importance": 0.35,
      "direction": "negative",
      "description": "Low credit score (580) below recommended threshold"
    },
    {
      "feature": "debt_to_income_ratio",
      "importance": 0.25,
      "direction": "negative",
      "description": "High DTI (55%) may affect repayment capacity"
    }
  ]
}
```

---

## 4. 🧪 A/B Testing Framework

### What is A/B Testing for ML?

Test new ML models against current production models with real traffic before full rollout. Measure actual business impact.

### Key Features

- **Traffic Split**: Route X% traffic to new model
- **Statistical Significance**: Automatic significance testing
- **Auto Winner Selection**: Declares winner when significant
- **Safety Guards**: Minimum samples, max duration limits

### API Endpoints

```
POST /api/v1/advanced-ml/ab-test/create
POST /api/v1/advanced-ml/ab-test/{id}/start
GET  /api/v1/advanced-ml/ab-test/{id}/results
GET  /api/v1/advanced-ml/ab-test/list
POST /api/v1/advanced-ml/ab-test/calculate-sample-size
```

### Example Test

```python
# 1. Create test
experiment = requests.post(".../ab-test/create", json={
    "name": "Model V2 vs V1",
    "description": "Test new gradient boosting model",
    "traffic_split": 0.3,  # 30% to new model
    "primary_metric": "accuracy",
    "min_samples": 1000,
    "max_duration_days": 14
})

# 2. Start test
requests.post(f".../ab-test/{experiment_id}/start")

# 3. Check results
results = requests.get(f".../ab-test/{experiment_id}/results")

# Response
{
  "status": "running",
  "variants": [
    {"name": "Control (A)", "sample_count": 1500, "metrics": {...}},
    {"name": "Treatment (B)", "sample_count": 500, "metrics": {...}}
  ],
  "lift_analysis": {
    "lift_percentage": 5.2,
    "recommendation": "Strong recommendation: Roll out treatment"
  }
}
```

---

## 📊 Quick Reference

### Health Check All Services

```bash
# GNN Fraud Detection
curl http://localhost:8000/api/v1/advanced-ml/fraud-detection/health

# Advanced ML Overview
curl http://localhost:8000/api/v1/advanced-ml/overview \
  -H "Authorization: Bearer TOKEN"
```

### Complete Test Suite

```bash
#!/bin/bash

# 1. Test fraud detection
echo "Testing GNN Fraud Detection..."
curl -X POST http://localhost:8000/api/v1/advanced-ml/fraud-detection/analyze \
  -H "Authorization: Bearer $TOKEN" \
  -d '{"application_id":"TEST1","applicant_name":"Test User","phone":"9999999999"}'

# 2. Test explainability
echo "Testing Explainability..."
curl -X POST http://localhost:8000/api/v1/advanced-ml/explain/prediction \
  -H "Authorization: Bearer $TOKEN" \
  -d '{
    "features": {"credit_score": 650, "annual_income": 500000},
    "prediction": 0,
    "probability": 0.7
  }'

# 3. Test A/B test creation
echo "Testing A/B Testing..."
curl -X POST http://localhost:8000/api/v1/advanced-ml/ab-test/create \
  -H "Authorization: Bearer $TOKEN" \
  -d '{"name":"Test Exp","description":"Testing","traffic_split":0.5}'
```

---

## 🔧 Configuration

### Environment Variables

```bash
# Federated Learning
FEDERATED_LEARNING_ENABLED=true
FEDERATED_MIN_CLIENTS=3
FEDERATED_ROUNDS=10

# A/B Testing
AB_TEST_DEFAULT_DURATION=30
AB_TEST_MIN_SAMPLES=1000
AB_TEST_CONFIDENCE_LEVEL=0.95

# GNN
GNN_FRAUD_THRESHOLD=0.6
GNN_MAX_DEPTH=2
```

---

## 📈 Monitoring

### Key Metrics to Track

| Metric | Target | Alert If |
|--------|--------|----------|
| Fraud Detection Accuracy | >90% | <85% |
| False Positive Rate | <5% | >10% |
| A/B Test Duration | <30 days | >45 days |
| FL Round Time | <1 hour | >2 hours |
| Explanation Requests | <100ms | >500ms |

---

## 🚀 Production Deployment Tips

### 1. GNN Fraud Detection
- Build graph incrementally as applications arrive
- Cache frequent lookups
- Set fraud threshold based on false positive tolerance

### 2. Federated Learning
- Use secure aggregation for model updates
- Monitor client participation rates
- Set minimum client threshold to prevent bias

### 3. A/B Testing
- Always have automatic rollback plan
- Monitor business metrics, not just ML metrics
- Don't stop tests early (wait for significance)

### 4. Model Explainability
- Cache explanations for similar inputs
- Provide actionable recommendations
- Log all explanations for compliance

---

## 📚 Further Reading

- [Graph Neural Networks Paper](https://arxiv.org/abs/1810.00826)
- [Federated Learning Paper](https://arxiv.org/abs/1602.05629)
- [SHAP Documentation](https://shap.readthedocs.io/)
- [A/B Testing Best Practices](https://stats.stackexchange.com/questions/192752)

---

## ✅ Checklist

- [ ] GNN fraud detector tested with sample data
- [ ] Federated learning clients registered
- [ ] Model explainability generates clear insights
- [ ] A/B test framework validated
- [ ] All APIs return consistent responses
- [ ] Error handling implemented
- [ ] Monitoring dashboards set up
- [ ] Documentation complete

**Phase 10 Complete! 🎉**
