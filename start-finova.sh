#!/bin/bash

# =============================================================================
# Finova - Quick Start Script for Linux/Mac
# Run: chmod +x start-finova.sh && ./start-finova.sh
# =============================================================================

set -e

echo "=========================================="
echo "  FINOVA - AI Loan Management System"
echo "=========================================="
echo ""

# Check if Docker is running
if ! docker info > /dev/null 2>&1; then
    echo "ERROR: Docker is not running! Please start Docker Desktop first."
    exit 1
fi

echo "[1/3] Checking Docker Compose..."
if ! command -v docker-compose &> /dev/null; then
    echo "ERROR: docker-compose not found!"
    exit 1
fi
echo "      Docker Compose is ready! ✅"

echo ""
echo "[2/3] Creating necessary directories..."
mkdir -p Data/models Data/knowledge_base Data/uploads
echo "      Directories created! ✅"

echo ""
echo "[3/3] Starting Finova services..."
echo "This may take a few minutes for the first time..."
echo ""

# Run docker-compose
docker-compose up --build -d

echo ""
echo "Waiting for services to be ready..."
sleep 30

echo ""
echo "=========================================="
echo "    FINOVA IS READY! 🎉"
echo "=========================================="
echo ""
echo "   Frontend:   http://localhost:3000"
echo "   Backend API: http://localhost:8000"
echo "   API Docs:    http://localhost:8000/docs"
echo "   pgAdmin:     http://localhost:5050"
echo "   OpenSearch:  http://localhost:9200"
echo "   Redis:       localhost:6379"
echo "   PostgreSQL:  localhost:5432"
echo ""
echo "Credentials:"
echo "   pgAdmin: admin@finova.com / admin123"
echo "   DB: finova / finova123"
echo ""
echo "Useful commands:"
echo "   View logs:    docker-compose logs -f"
echo "   Stop:         docker-compose down"
echo "   Stop + data:  docker-compose down -v"
echo ""
