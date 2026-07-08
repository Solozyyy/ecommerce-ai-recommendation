@echo off
REM ========================================
REM START AI SERVICE (LOCAL)
REM Runs on localhost:8007
REM Docker container is just a proxy
REM ========================================

echo ========================================
echo Starting AI Service (Local Mode)
echo ========================================
echo.

REM Check if Neo4j is running
docker ps | findstr neo4j >nul
if errorlevel 1 (
    echo [ERROR] Neo4j is not running!
    echo Please start: docker-compose up -d neo4j
    pause
    exit /b 1
)
echo [OK] Neo4j is running

REM Check if Redis is running
docker ps | findstr redis >nul
if errorlevel 1 (
    echo [ERROR] Redis is not running!
    echo Please start: docker-compose up -d redis
    pause
    exit /b 1
)
echo [OK] Redis is running

echo.
echo ========================================
echo Starting AI Service...
echo ========================================
echo.
echo Service will run on: http://localhost:8007
echo Docker proxy will forward to this service
echo.
echo Press CTRL+C to stop
echo ========================================
echo.

REM Change to ai-service directory
cd /d "%~dp0tieuluan1\services\ai-service"

REM Start service
python run_minimal.py
