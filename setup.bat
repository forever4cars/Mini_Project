@echo off
REM ============================================================
REM  setup.bat — Install all Python dependencies
REM  Run this ONCE before starting the app.
REM
REM  Usage (from project root):
REM    setup.bat
REM ============================================================

echo.
echo =====================================================
echo   Student Stress Predictor — Setup
echo =====================================================
echo.

REM Check Python is available
python --version >nul 2>&1
IF ERRORLEVEL 1 (
    echo [ERROR] Python not found. Please install Python 3.8+
    echo         from https://www.python.org/downloads/
    pause
    exit /b 1
)

echo [1/3] Upgrading pip...
python -m pip install --upgrade pip --quiet

echo [2/3] Installing dependencies...
python -m pip install flask flask-cors flask-dance scikit-learn pandas werkzeug requests-oauthlib

echo [3/3] Pre-training the ML model...
python backend\train_model.py

echo.
echo =====================================================
echo   Setup complete!
echo   Run start.bat to launch the app.
echo =====================================================
echo.
pause
