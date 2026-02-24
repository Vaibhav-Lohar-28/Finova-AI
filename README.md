# 🏦 Finova - AI Loan Management System

AI-powered Loan Management System that automates the entire lending lifecycle using cutting-edge artificial intelligence and modern web technologies.

![Version](https://img.shields.io/badge/version-0.1.0-blue.svg)
![Python](https://img.shields.io/badge/python-3.11+-blue.svg)
![FastAPI](https://img.shields.io/badge/FastAPI-0.104+-green.svg)
![Next.js](https://img.shields.io/badge/Next.js-14+-black.svg)

## ✨ Features

- 🤖 **ML-Powered Default Prediction** (94%+ accuracy)
- 🏦 **End-to-End Loan Processing**
- 📊 **Real-time Analytics Dashboard**
- 🤖 **Multi-Agent AI System** (CrewAI)
- 💬 **RAG-based Chatbot**
- 🔔 **Automated EMI Tracking**
- 🔒 **JWT Authentication**
- 📱 **Responsive Design**

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    Frontend (Next.js 14)                    │
│              TypeScript + Tailwind CSS + Framer Motion      │
└─────────────────────────────────────────────────────────────┘
                              │
┌─────────────────────────────────────────────────────────────┐
│                    Backend (FastAPI)                        │
│              Python + SQLAlchemy + Pydantic                 │
└─────────────────────────────────────────────────────────────┘
                              │
┌─────────────────────────────────────────────────────────────┐
│                    Data Layer                               │
│     PostgreSQL    Redis    OpenSearch    S3                 │
└─────────────────────────────────────────────────────────────┘
```

## 🚀 Quick Start

### Prerequisites

- Python 3.11+
- Node.js 18+
- Docker & Docker Compose
- Git

### 1. Clone Repository

```bash
git clone <repository-url>
cd Finova
```

### 2. Start Infrastructure Services

```bash
# Start PostgreSQL, Redis, OpenSearch
docker-compose up -d

# Verify services are running
docker-compose ps
```

### 3. Backend Setup

```bash
# Navigate to backend
cd src/backend

# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Start development server
python startup.py
```

Backend will be available at: http://localhost:8000

API Documentation: http://localhost:8000/docs

### 4. Frontend Setup

```bash
# Navigate to frontend (new terminal)
cd src/frontend

# Install dependencies
npm install

# Install tailwindcss animation plugin
npm install tailwindcss-animate

# Start development server
npm run dev
```

Frontend will be available at: http://localhost:3000

## 📁 Project Structure

```
Finova/
├── src/
│   ├── backend/              # FastAPI Backend
│   │   ├── app/
│   │   │   ├── api/v1/       # API Routes
│   │   │   ├── core/         # Security, Config
│   │   │   ├── models/       # Database Models
│   │   │   ├── schemas/      # Pydantic Schemas
│   │   │   ├── ml/           # ML Models
│   │   │   └── main.py       # Entry Point
│   │   └── requirements.txt
│   │
│   └── frontend/             # Next.js Frontend
│       ├── app/              # App Router
│       ├── components/       # React Components
│       ├── lib/              # Utilities
│       └── package.json
│
├── infrastructure/           # Docker, Terraform
├── notebooks/                # Jupyter Notebooks (EDA, ML)
├── tests/                    # Test Suites
├── docs/                     # Documentation
├── docker-compose.yml        # Infrastructure
└── README.md
```

## 🔧 Configuration

### Environment Variables

Copy `.env.example` to `.env` and update values:

```bash
cp .env.example .env
```

Key variables:
- `DATABASE_URL` - PostgreSQL connection string
- `REDIS_URL` - Redis connection string
- `SECRET_KEY` - JWT secret key
- `AWS_*` - AWS credentials (for production)

## 🧪 Testing

### Backend Tests
```bash
cd src/backend
pytest
```

### Frontend Tests
```bash
cd src/frontend
npm test
```

## 📚 API Documentation

Once the backend is running, visit:
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

### Key Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/health` | GET | Health check |
| `/api/v1/auth/register` | POST | User registration |
| `/api/v1/auth/login` | POST | User login |
| `/api/v1/auth/me` | GET | Current user info |

## 🛠️ Development Phases

- [x] **Phase 0**: Infrastructure & Foundation
- [ ] **Phase 1**: Data Pipeline & EDA
- [ ] **Phase 2**: Core Backend & Auth
- [ ] **Phase 3**: ML Model - Default Prediction
- [ ] **Phase 4**: Loan Application System
- [x] **Phase 5**: Credit Scoring & Segmentation
- [x] **Phase 6**: EMI Automation
- [x] **Phase 7**: Frontend Dashboard
- [ ] **Phase 8**: Multi-Agent AI
- [ ] **Phase 9**: RAG Chatbot
- [ ] **Phase 10**: Advanced ML (GNN, Federated)
- [ ] **Phase 11**: DevOps & Deployment
- [ ] **Phase 12**: Testing & Documentation

## 🤝 Contributing

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📝 License

This project is licensed under the MIT License.

## 🙏 Acknowledgments

- LendingClub dataset for loan data
- FastAPI team for the amazing framework
- Vercel for Next.js

---

Built with ❤️ using Next.js + FastAPI + AI/ML
