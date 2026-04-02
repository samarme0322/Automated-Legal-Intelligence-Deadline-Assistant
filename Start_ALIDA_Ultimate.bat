@echo off
TITLE ALIDA Ultimate (V3) Runner

echo ==========================================================
echo           Starting ALIDA Ultimate Engine       
echo ==========================================================

cd /D "%~dp0"

echo -^> Activating Virtual Environment...
IF EXIST "venv\Scripts\activate.bat" (
    call venv\Scripts\activate.bat
) ELSE (
    echo [!] Virtual environment not found. Please run 'python -m venv venv' first.
    pause
    exit /b 1
)

echo.
echo [OK] ALIDA Ultimate V3 is live!
echo [Web] Launching Application Dashboard: http://127.0.0.1:8000
echo ==========================================================
echo Press [CTRL+C] or close this Terminal window to safely shut down.

start http://127.0.0.1:8000

echo -^> Initializing FastAPI Core...
uvicorn backend.main:app --host 127.0.0.1 --port 8000
