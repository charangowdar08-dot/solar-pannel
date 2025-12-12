@echo off
echo Starting Solar Panel Analyzer...
echo.
echo Starting Backend (Flask + PySpark)...
start cmd /k "cd backend && python app.py"
timeout /t 3
echo.
echo Starting Frontend (React + Vite)...
start cmd /k "cd frontend && npm run dev"
echo.
echo Both servers are starting...
echo Backend: http://localhost:5000
echo Frontend: http://localhost:3000
echo.
pause
