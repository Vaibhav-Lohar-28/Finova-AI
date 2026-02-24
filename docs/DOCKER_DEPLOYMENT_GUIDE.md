# Finova Docker Deployment Guide

Complete guide for deploying Finova using Docker and Docker Compose.

---

## 📋 Prerequisites

### Required Software
- Docker Engine 24.0+
- Docker Compose 2.20+
- Make (optional but recommended)

### System Requirements
- **CPU**: 4+ cores recommended
- **RAM**: 8GB minimum, 16GB recommended
- **Storage**: 50GB free space
- **OS**: Linux (Ubuntu 22.04+), macOS, or Windows with WSL2

---

## 🚀 Quick Start

### 1. Clone Repository

```bash
git clone https://github.com/yourusername/finova.git
cd finova
```

### 2. Configure Environment

```bash
# Copy example environment file
cp .env.example .env

# Edit .env with your settings
nano .env
```

### 3. Start Development Environment

```bash
# Using Make (recommended)
make dev

# Or using Docker Compose directly
docker-compose -f docker-compose.dev.yml up -d
```

### 4. Access Services

| Service | URL | Credentials |
|---------|-----|-------------|
| Frontend | http://localhost:3000 | - |
| Backend API | http://localhost:8000 | - |
| API Docs | http://localhost:8000/docs | - |
| pgAdmin | http://localhost:5050 | admin@finova.bank / admin123 |
| Redis Commander | http://localhost:8081 | - |

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                        Nginx (80/443)                           │
│                    Reverse Proxy + SSL                          │
└──────────────────────┬──────────────────────────────────────────┘
                       │
       ┌───────────────┼───────────────┐
       │               │               │
┌──────▼──────┐ ┌──────▼──────┐ ┌──────▼──────┐
│  Frontend   │ │   Backend   │ │   API Docs  │
│   :3000     │ │    :8000    │ │             │
└─────────────┘ └──────┬──────┘ └─────────────┘
                       │
       ┌───────────────┼───────────────┐
       │               │               │
┌──────▼──────┐ ┌──────▼──────┐ ┌──────▼──────┐
│  PostgreSQL │ │    Redis    │ │  OpenSearch │
│    :5432    │ │    :6379    │ │    :9200    │
└─────────────┘ └─────────────┘ └─────────────┘
```

---

## 🔧 Configuration

### Environment Variables

Create `.env` file in project root:

```bash
# Required
SECRET_KEY=$(openssl rand -hex 32)
DATABASE_URL=postgresql://finova:secure-password@postgres:5432/finova_db
REDIS_URL=redis://redis:6379/0

# Optional
ENVIRONMENT=production
DEBUG=false
```

### SSL Certificates (Production)

For production, mount SSL certificates:

```bash
# Create SSL directory
mkdir -p infrastructure/nginx/ssl

# Copy certificates
cp your-cert.pem infrastructure/nginx/ssl/cert.pem
cp your-key.pem infrastructure/nginx/ssl/key.pem
```

---

## 🎯 Deployment Modes

### Development Mode

Best for local development with hot reload.

```bash
# Start all services
make dev

# View logs
make dev-logs

# Stop services
make dev-stop

# Clean up (removes volumes)
make dev-clean
```

**Features:**
- Hot reload for backend and frontend
- Debug mode enabled
- Volume mounts for live code changes
- Development tools (pgAdmin, Redis Commander)
- Local Ollama instance

### Production Mode

For production deployment.

```bash
# Start production stack
make prod

# View logs
make prod-logs

# Update with latest images
make prod-update

# Stop production
make prod-stop
```

**Features:**
- Multi-stage optimized builds
- Non-root containers
- Health checks
- Automatic restart
- Resource limits
- Nginx reverse proxy
- SSL/TLS support

---

## 📊 Common Operations

### View Logs

```bash
# All services
make logs

# Specific service
make logs-backend
make logs-frontend
make logs-db

# Using Docker Compose
docker-compose -f docker-compose.prod.yml logs -f backend
```

### Database Operations

```bash
# Backup database
make backup

# Restore database
make restore FILE=backups/backup_20240120_120000.sql

# Open database shell
make shell-db

# Run migrations
make db-migrate

# Seed sample data
make seed
```

### Build Images

```bash
# Build all images
make build

# Build specific image
docker build -t finova/backend:latest ./src/backend --target production
docker build -t finova/frontend:latest ./src/frontend --target production
```

### Push to Registry

```bash
# Login to registry
docker login ghcr.io

# Tag images
docker tag finova/backend:latest ghcr.io/yourusername/finova/backend:latest
docker tag finova/frontend:latest ghcr.io/yourusername/finova/frontend:latest

# Push images
docker push ghcr.io/yourusername/finova/backend:latest
docker push ghcr.io/yourusername/finova/frontend:latest
```

---

## 🔍 Monitoring

### Health Checks

All services have built-in health checks:

```bash
# Check all services
docker-compose -f docker-compose.prod.yml ps

# Check specific service health
curl http://localhost/health
curl http://localhost:8000/health
```

### Prometheus Metrics

Access Prometheus at http://localhost:9090 (production)

Available metrics:
- Backend API metrics
- System metrics (CPU, memory, disk)
- Database metrics
- Redis metrics
- Nginx metrics

### Grafana Dashboards

Access Grafana at http://localhost:3001 (production)

Default dashboards:
- Application Overview
- Database Performance
- API Latency
- Error Rates

---

## 🔒 Security

### Container Security

- **Non-root users**: All containers run as non-root
- **Read-only filesystems**: Where possible
- **Security headers**: Nginx adds security headers
- **Rate limiting**: API endpoints are rate-limited

### Network Security

- **Internal networks**: Services communicate via internal Docker network
- **Port exposure**: Only necessary ports exposed
- **Database**: Not exposed externally in production

### Secrets Management

Never commit secrets to git:

```bash
# Add to .gitignore
.env
*.pem
*.key
```

Use Docker secrets for production:

```yaml
secrets:
  db_password:
    external: true
```

---

## 🐛 Troubleshooting

### Container Won't Start

```bash
# Check logs
docker-compose -f docker-compose.prod.yml logs <service-name>

# Check resource usage
docker stats

# Restart service
docker-compose -f docker-compose.prod.yml restart <service-name>
```

### Database Connection Issues

```bash
# Check if database is ready
docker-compose -f docker-compose.prod.yml exec postgres pg_isready -U finova

# Check connection from backend
docker-compose -f docker-compose.prod.yml exec backend python -c "from app.database import engine; print('Connected')"
```

### Ollama Not Responding

```bash
# Check Ollama status
curl http://localhost:11434/api/tags

# Pull models manually
docker-compose -f docker-compose.prod.yml exec ollama ollama pull mistral
```

### Memory Issues

```bash
# Free up space
docker system prune -a --volumes

# Check disk usage
docker system df
```

---

## 📈 Scaling

### Horizontal Scaling

Add more backend instances:

```yaml
services:
  backend:
    deploy:
      replicas: 3
```

### Vertical Scaling

Adjust resource limits:

```yaml
services:
  backend:
    deploy:
      resources:
        limits:
          cpus: '2'
          memory: 4G
        reservations:
          cpus: '1'
          memory: 2G
```

### Database Scaling

For high-load scenarios:

1. Use managed PostgreSQL (AWS RDS, Google Cloud SQL)
2. Set up read replicas
3. Configure connection pooling (PgBouncer)

---

## 🔄 Updates

### Rolling Updates

```bash
# Pull latest images
docker-compose -f docker-compose.prod.yml pull

# Update with zero downtime
docker-compose -f docker-compose.prod.yml up -d --no-deps --scale backend=2 backend
docker-compose -f docker-compose.prod.yml up -d --scale backend=1 backend
```

### Database Migrations

```bash
# Backup first
make backup

# Run migrations
docker-compose -f docker-compose.prod.yml exec backend alembic upgrade head

# Rollback if needed
docker-compose -f docker-compose.prod.yml exec backend alembic downgrade -1
```

---

## 🧹 Cleanup

```bash
# Stop all services
make prod-stop

# Remove containers
make clean

# Remove everything (including volumes)
docker-compose -f docker-compose.prod.yml down -v

# Remove unused images
docker image prune -a
```

---

## 📚 Additional Resources

- [Docker Documentation](https://docs.docker.com/)
- [Docker Compose Reference](https://docs.docker.com/compose/compose-file/)
- [Nginx Documentation](https://nginx.org/en/docs/)
- [Prometheus Monitoring](https://prometheus.io/docs/)

---

## ✅ Checklist

Before going to production:

- [ ] Environment variables configured
- [ ] SSL certificates installed
- [ ] Database migrations run
- [ ] Health checks passing
- [ ] Monitoring enabled
- [ ] Backups configured
- [ ] Security headers verified
- [ ] Rate limiting tested
- [ ] Logs rotating properly
- [ ] Disaster recovery plan documented

---

## 📞 Support

For issues or questions:
- GitHub Issues: https://github.com/yourusername/finova/issues
- Email: devops@finova.bank
- Documentation: https://docs.finova.bank
