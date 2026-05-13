@echo off
REM ============================================================
REM  start.bat — Launch the Flask backend and open the frontend
REM
REM  Usage (from project root):
REM    start.bat
REM ============================================================

echo.
echo =====================================================
echo   Student Stress Predictor — Starting server
echo =====================================================
echo.
echo  Backend : http://127.0.0.1:5000
echo  Frontend: open frontend\login.html in your browser
echo.
echo  Press Ctrl+C to stop the server.
echo =====================================================
echo.

REM Open login page in the default browser (after a short delay)
start "" cmd /c "timeout /t 2 /nobreak >nul && start frontend\login.html"

REM Start Flask
python backend\app.py
