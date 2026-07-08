@echo off
REM ========================================
REM RESTART AI SERVICE
REM Stop and restart the AI service
REM ========================================

echo Stopping AI service...
taskkill /F /FI "WINDOWTITLE eq AI Service*" 2>nul
timeout /t 2 /nobreak >nul

echo.
echo Starting AI service...
cd /d "%~dp0tieuluan1\services\ai-service"
start "AI Service" python run_minimal.py

echo.
echo AI Service restarted!
echo Check the new window for logs.
pause
