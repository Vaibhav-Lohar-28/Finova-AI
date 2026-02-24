# =============================================================================
# Finova - Quick Start Script for Windows
# Run this file to start the complete Finova system!
# =============================================================================

echo "=========================================="
echo "  FINOVA - AI Loan Management System"
echo "=========================================="
echo.

# Check if Docker is running
docker info >nul 2>&1
if errorlevel 1 (
    echo ERROR: Docker is not running! Please start Docker Desktop first.
    exit /b 1
)

echo [1/3] Checking Docker Compose...
docker-compose --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: docker-compose not found!
    exit /b 1
)
echo      Docker Compose is ready! 

echo.
echo [2/3] Creating necessary directories...
if not exist "Data\models" mkdir "Data\models"
if not exist "Data\knowledge_base" mkdir "Data\knowledge_base"
if not exist "Data\uploads" mkdir "Data\uploads"
echo      Directories created!

echo.
echo [3/3] Starting Finova services...
echo This may take a few minutes for the first time...
echo.

# Run docker-compose
docker-compose up --build -d

echo.
echo ==========================================
echo    FINOVA IS STARTING! 

echo ==========================================
echo.
echo Wait 30 seconds for all services to be ready...
echo.
timeout /t 30 /nobreak >nul

echo Service Status:
docker-compose ps

echo.
echo ==========================================
echo    FINOVA IS READY! 

echo ==========================================
echo.
echo   Frontend:   http://localhost:3000
echo   Backend API: http://localhost:8000
echo   API Docs:    http://localhost:8000/docs
echo   pgAdmin:     http://localhost:5050
echo   OpenSearch:  http://localhost:9200
echo   Redis:       localhost:6379
echo   PostgreSQL:  localhost:5432
echo.
echo Credentials:
echo   pgAdmin: admin@finova.com / admin123
echo   DB: finova / finova123
echo.
echo Useful commands:
echo   View logs:    docker-compose logs -f
echo   Stop:         docker-compose down
echo   Stop + delete data: docker-compose down -v
echo.
pause
