# Phase 5: Credit Scoring & Customer Segmentation

## Overview

Phase 5 implements a comprehensive **Credit Scoring System** (0-850 scale similar to CIBIL/FICO) and **Customer Segmentation** using K-Means clustering for the Finova Loan Management System.

## Features

### 🎯 Credit Scoring Engine

- **Score Range**: 300-850 (industry standard)
- **Factors**:
  - Payment History (35%)
  - Credit Utilization (30%)
  - Credit History Length (15%)
  - Credit Mix (10%)
  - New Credit (10%)

- **Risk Categories**:
  - **Low Risk**: < 10% default probability
  - **Medium Risk**: 10-25% default probability
  - **High Risk**: > 25% default probability

- **Score Ranges**:
  - **Excellent (750-850)**: Premium rates eligibility
  - **Good (700-749)**: Competitive rates
  - **Fair (650-699)**: Standard rates
  - **Poor (550-649)**: Higher rates
  - **Very Poor (300-549)**: Limited options

### 🧩 Customer Segmentation

Segments customers into 6 categories using K-Means clustering:

| Segment | Description | Avg Score | Interest Rate | Strategy |
|---------|-------------|-----------|---------------|----------|
| **VIP** | Highest value, excellent credit | 780+ | 8.5-11% | White glove service |
| **Premium** | Good value, good credit | 720+ | 9.5-12.5% | Priority service |
| **Standard** | Average customers | 680 | 11-14% | Standard service |
| **Growing** | New/potential growth | 650 | 12-15% | Onboarding focus |
| **High Risk** | Need monitoring | 580 | 14-18% | Risk-based pricing |
| **At Risk** | Financial distress | 550 | 16-20% | Retention focus |

## API Endpoints

### Credit Score APIs

| Endpoint | Method | Auth | Description |
|----------|--------|------|-------------|
| `/api/v1/credit-score/calculate` | POST | ✅ | Calculate credit score |
| `/api/v1/credit-score/my-score` | GET | ✅ | Get current user's score |
| `/api/v1/credit-score/history` | GET | ✅ | Get score history |
| `/api/v1/credit-score/improvement-tips` | GET | ✅ | Get personalized tips |

### Segmentation APIs

| Endpoint | Method | Auth | Description |
|----------|--------|------|-------------|
| `/api/v1/credit-score/segment` | POST | ✅ | Segment customer |
| `/api/v1/credit-score/my-segment` | GET | ✅ | Get user's segment |

### Admin APIs

| Endpoint | Method | Auth | Description |
|----------|--------|------|-------------|
| `/api/v1/credit-score/admin/analytics` | GET | 👑 | Segment analytics |
| `/api/v1/credit-score/admin/user/{id}/score` | GET | 👑 | View user score |

## Usage Examples

### Calculate Credit Score

```bash
curl -X POST http://localhost:8000/api/v1/credit-score/calculate \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{}'
```

Response:
```json
{
  "score": 742,
  "range": "good",
  "rating": "Good",
  "default_probability": 0.12,
  "risk_category": "low",
  "factors": [
    {
      "name": "Payment History",
      "weight": 35,
      "score_contribution": 260,
      "rating": "excellent",
      "details": "98% on-time payments"
    }
  ],
  "recommendations": [
    "Eligible for competitive rates (starting at 10.5%)",
    "Good chances for loan approval"
  ],
  "improvement_tips": [
    "Continue maintaining your excellent credit habits"
  ],
  "calculated_at": "2024-01-15T10:30:00Z",
  "expires_at": "2024-02-14T10:30:00Z"
}
```

### Get Customer Segment

```bash
curl http://localhost:8000/api/v1/credit-score/my-segment \
  -H "Authorization: Bearer YOUR_TOKEN"
```

Response:
```json
{
  "segment": "premium",
  "segment_name": "Premium Customers",
  "description": "High value customers with good credit",
  "recommended_products": ["Personal Loan", "Car Loan", "Credit Card"],
  "interest_rate_range": [9.5, 12.5],
  "max_loan_multiplier": 8.0,
  "lifetime_value_estimate": 150000,
  "churn_risk": "low"
}
```

## Model Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    Credit Scoring Engine                     │
├─────────────────────────────────────────────────────────────┤
│  Payment History (35%)                                      │
│  ├── On-time payment ratio                                  │
│  ├── Late payment severity (30/60/90 days)                  │
│  └── Recent delinquencies                                   │
├─────────────────────────────────────────────────────────────┤
│  Credit Utilization (30%)                                   │
│  ├── Revolving balance / limit ratio                        │
│  └── Debt-to-income adjustment                              │
├─────────────────────────────────────────────────────────────┤
│  Credit History Length (15%)                                │
│  └── Average account age                                    │
├─────────────────────────────────────────────────────────────┤
│  Credit Mix (10%)                                           │
│  └── Variety of credit types                                │
├─────────────────────────────────────────────────────────────┤
│  New Credit (10%)                                           │
│  ├── Recent inquiries                                       │
│  └── Bankruptcies/public records                            │
└─────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────┐
│              Customer Segmentation (K-Means)                 │
├─────────────────────────────────────────────────────────────┤
│  Features:                                                   │
│  ├── Credit score (normalized)                              │
│  ├── Annual income (normalized)                             │
│  ├── Total loan amount                                      │
│  ├── Active loans                                           │
│  ├── Payment consistency                                    │
│  ├── Credit utilization                                     │
│  ├── Account age                                            │
│  ├── Transaction frequency                                  │
│  ├── Average transaction amount                             │
│  └── Digital engagement score                               │
└─────────────────────────────────────────────────────────────┘
```

## Training Pipeline

Run the training pipeline to generate segmentation model:

```bash
cd src/backend
python -m app.ml.credit_scoring.train_models
```

This will:
1. Generate sample training data (2000 records)
2. Train K-Means clustering model
3. Save model to `data/models/segmentation_model.pkl`
4. Validate models on sample data

## Database Schema

### credit_scores Table
```sql
CREATE TABLE credit_scores (
    id INTEGER PRIMARY KEY,
    user_id INTEGER NOT NULL,
    score INTEGER NOT NULL,
    range_category VARCHAR(20),
    rating VARCHAR(20),
    default_probability NUMERIC(5,4),
    risk_category VARCHAR(20),
    payment_history_score NUMERIC(5,2),
    payment_history_rating VARCHAR(20),
    credit_utilization_score NUMERIC(5,2),
    credit_utilization_rating VARCHAR(20),
    ...
    factors_detail JSON,
    recommendations JSON,
    improvement_tips JSON,
    input_features JSON,
    model_version VARCHAR(20),
    calculated_at TIMESTAMP,
    expires_at TIMESTAMP
);
```

### user_segments Table
```sql
CREATE TABLE user_segments (
    id INTEGER PRIMARY KEY,
    user_id INTEGER NOT NULL,
    segment VARCHAR(50) NOT NULL,
    segment_name VARCHAR(100),
    cluster_id INTEGER,
    cluster_confidence NUMERIC(3,3),
    features_snapshot JSON,
    vs_segment_avg JSON,
    lifetime_value_estimate NUMERIC(12,2),
    churn_risk VARCHAR(20),
    model_version VARCHAR(20),
    segmented_at TIMESTAMP
);
```

## Testing

Run tests:

```bash
cd tests
pytest test_credit_scoring.py -v
```

## Future Enhancements

1. **Alternative Data**: Incorporate utility payments, rent payments, etc.
2. **Behavioral Scoring**: Add transaction pattern analysis
3. **Social Credit**: Optional social factors (with consent)
4. **Real-time Updates**: Dynamic score updates based on recent activity
5. **Explainable AI**: SHAP values for factor importance
6. **Custom Models**: Segment-specific scoring models

## References

- [CIBIL Score Range](https://www.cibil.com/freecibilscore)
- [FICO Score Factors](https://www.myfico.com/credit-education/whats-in-your-credit-score)
- [K-Means Clustering](https://scikit-learn.org/stable/modules/clustering.html#k-means)
