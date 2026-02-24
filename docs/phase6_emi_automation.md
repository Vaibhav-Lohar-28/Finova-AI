# Phase 6: EMI Automation System

## Overview

Phase 6 implements a comprehensive **EMI Automation System** that handles:
- Automated payment processing
- Overdue detection and penalty calculation
- Multi-channel payment reminders
- Auto-debit simulation
- EMI analytics and reporting

## Features

### 💰 Payment Processing

**Payment Modes Supported:**
- UPI (Unified Payments Interface)
- Bank Transfer / NEFT / RTGS
- Credit/Debit Card
- Net Banking
- Cash (at branches)
- Auto-Debit (NACH/ECS)

**Payment Workflow:**
```
1. User initiates payment
2. Validate EMI status
3. Process payment
4. Update EMI status
5. Send confirmation
6. Update loan status (if all EMIs paid)
```

### ⚠️ Overdue Management

**Overdue Detection:**
- Daily automated check
- Grace period: 3 days (no penalty)
- Penalty calculation: 0.1% per day after grace period
- Maximum penalty: 50% of EMI amount

**Penalty Formula:**
```
if days_overdue <= 3:
    penalty = 0
else:
    penalty_days = days_overdue - 3
    penalty = EMI_amount × 0.001 × penalty_days
    penalty = min(penalty, EMI_amount × 0.5)
```

### 📧 Automated Reminders

**Reminder Schedule:**

| Type | Timing | Channels |
|------|--------|----------|
| Pre-due (7 days) | Before due date | Email, SMS |
| Pre-due (3 days) | Before due date | Email, SMS, Push |
| Pre-due (1 day) | Before due date | Email, SMS, Push |
| Overdue (1 day) | After due date | Email, SMS |
| Overdue (3 days) | After due date | Email, SMS |
| Overdue (7 days) | After due date | Email, SMS |
| Overdue (15 days) | After due date | Email, SMS |
| Overdue (30 days) | After due date | Email, SMS |

### 🔄 Auto-Debit

**Process:**
1. Runs early morning on due date
2. Attempts to debit EMI amount from registered account
3. Success: Mark EMI as paid, send confirmation
4. Failure: Send failure notification, mark for manual payment

**Simulated Success Rate:** 95%

## API Endpoints

### Customer Endpoints

| Endpoint | Method | Auth | Description |
|----------|--------|------|-------------|
| `/api/v1/emis/pay` | POST | ✅ | Pay an EMI |
| `/api/v1/emis/{id}/auto-debit` | POST | ✅ | Trigger auto-debit |
| `/api/v1/emis/my-emis` | GET | ✅ | Get all EMIs |
| `/api/v1/emis/overdue` | GET | ✅ | Get overdue EMIs |
| `/api/v1/emis/{id}` | GET | ✅ | Get EMI details |
| `/api/v1/emis/analytics/summary` | GET | ✅ | EMI analytics |

### Admin Endpoints

| Endpoint | Method | Auth | Description |
|----------|--------|------|-------------|
| `/api/v1/emis/admin/all-overdue` | GET | 👑 | All overdue EMIs |
| `/api/v1/emis/admin/{id}/waive-penalty` | POST | 👑 | Waive penalty |
| `/api/v1/emis/admin/update-overdue-status` | POST | 👑 | Trigger overdue check |
| `/api/v1/emis/admin/send-reminders` | POST | 👑 | Send reminders |
| `/api/v1/emis/admin/analytics/dashboard` | GET | 👑 | Admin dashboard |

## Usage Examples

### Pay EMI

```bash
curl -X POST http://localhost:8000/api/v1/emis/pay \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "emi_id": 123,
    "amount": 15000,
    "payment_mode": "upi",
    "payment_reference": "UPI123456789"
  }'
```

Response:
```json
{
  "success": true,
  "message": "Payment processed successfully",
  "emi_id": 123,
  "payment_id": 456,
  "amount_paid": 15000,
  "penalty_paid": 150,
  "balance_remaining": 0,
  "status": "paid",
  "transaction_id": "UPI123456789",
  "paid_at": "2024-01-15T10:30:00Z"
}
```

### Get Upcoming EMIs

```bash
curl http://localhost:8000/api/v1/emis/my-emis?upcoming_days=30 \
  -H "Authorization: Bearer YOUR_TOKEN"
```

Response:
```json
[
  {
    "id": 123,
    "loan_id": 456,
    "loan_number": "FNV202401010001",
    "emi_number": 5,
    "due_date": "2024-02-01T00:00:00Z",
    "amount": 15000,
    "principal": 12000,
    "interest": 3000,
    "penalty_amount": 0,
    "total_due": 15000,
    "status": "pending",
    "days_overdue": 0
  }
]
```

### Get EMI Analytics

```bash
curl http://localhost:8000/api/v1/emis/analytics/summary \
  -H "Authorization: Bearer YOUR_TOKEN"
```

Response:
```json
{
  "total_paid": 75000,
  "total_pending": 150000,
  "total_penalty": 450,
  "overdue_count": 1,
  "overdue_amount": 15000,
  "status_distribution": {
    "paid": 5,
    "pending": 10,
    "overdue": 1
  },
  "next_due_emi": {
    "id": 124,
    "due_date": "2024-02-01T00:00:00Z",
    "amount": 15000
  }
}
```

## Background Tasks

### Scheduled Tasks

| Task | Schedule | Description |
|------|----------|-------------|
| `daily_emi_tasks` | 6:00 AM Daily | Update overdue status, send reminders |
| `auto_debit_batch` | 8:00 AM Daily | Process auto-debits for due EMIs |
| `monthly_report` | 9:00 AM, 1st of Month | Generate collection report |
| `cleanup_notifications` | 2:00 AM Sunday | Cleanup old notification logs |

### Manual Task Execution

```python
from app.tasks import run_daily_emi_tasks, run_auto_debit_batch

# Run daily tasks
results = run_daily_emi_tasks()
print(results)

# Run auto-debit batch
results = run_auto_debit_batch()
print(results)
```

## Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    EMI Automation Service                    │
├─────────────────────────────────────────────────────────────┤
│                                                              │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐      │
│  │   Payment    │  │   Overdue    │  │   Reminder   │      │
│  │  Processing  │  │  Management  │  │    Engine    │      │
│  └──────────────┘  └──────────────┘  └──────────────┘      │
│         │                 │                 │               │
│         └─────────────────┼─────────────────┘               │
│                           │                                 │
│                    ┌──────────────┐                        │
│                    │ Notification │                        │
│                    │   Service    │                        │
│                    └──────────────┘                        │
│                           │                                 │
│              ┌────────────┼────────────┐                   │
│              ▼            ▼            ▼                   │
│         ┌────────┐   ┌────────┐   ┌────────┐              │
│         │ Email  │   │  SMS   │   │  Push  │              │
│         └────────┘   └────────┘   └────────┘              │
│                                                             │
└─────────────────────────────────────────────────────────────┘
```

## Database Schema

### EMI Table Updates

```sql
-- EMI status enum
EMI.status: pending | paid | overdue | partial

-- Payment tracking
EMI.paid_date: Timestamp
EMI.paid_amount: Decimal
EMI.payment_mode: String
EMI.payment_reference: String

-- Late payment
EMI.penalty_amount: Decimal (default 0)
EMI.days_overdue: Integer (default 0)

-- Notifications
EMI.reminder_sent: Boolean
EMI.reminder_sent_at: Timestamp
```

### Loan Payment Table

```sql
CREATE TABLE loan_payments (
    id INTEGER PRIMARY KEY,
    loan_id INTEGER NOT NULL,
    emi_id INTEGER,
    amount DECIMAL(10,2) NOT NULL,
    payment_date TIMESTAMP,
    payment_mode VARCHAR(50),
    payment_reference VARCHAR(100),
    status VARCHAR(20), -- completed, pending, failed
    ip_address VARCHAR(45),
    user_agent TEXT,
    notes TEXT,
    created_at TIMESTAMP
);
```

## Testing

Run EMI automation tests:

```bash
cd tests
pytest test_emi_automation.py -v
```

## Future Enhancements

1. **Payment Gateway Integration**
   - Razorpay
   - Stripe
   - PayU

2. **Real-time Notifications**
   - WebSocket for instant payment status
   - WhatsApp Business API

3. **Advanced Auto-Debit**
   - NACH mandate management
   - UPI AutoPay
   - Retry logic for failed debits

4. **Collection Management**
   - Collection agency integration
   - Legal notice automation
   - Settlement offers

5. **Payment Plans**
   - Restructuring options
   - Partial payment plans
   - Holiday period requests

## References

- [NACH - NPCI](https://www.npci.org.in/what-we-do/nach)
- [UPI AutoPay](https://www.npci.org.in/what-we-do/upi/upi-autopay)
- [RBI Guidelines on Penalty Charges](https://www.rbi.org.in/)
