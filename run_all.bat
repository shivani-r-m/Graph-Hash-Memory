@echo off
echo Starting Backend (FastAPI)...
start "Backend Server" cmd /k "cd backend && python -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000 || pause"

echo Starting Frontend (React)...
start "Frontend Dashboard" cmd /k "cd frontend && npm run dev || pause"

echo Servers are starting...
echo Backend: http://127.0.0.1:8000
echo Frontend: http://localhost:5173
pause
