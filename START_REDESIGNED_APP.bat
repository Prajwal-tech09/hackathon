@echo off
echo ========================================
echo   CI/CD Healing Agent - Redesigned UI
echo ========================================
echo.
echo Starting backend server on port 8000...
echo.
echo Frontend + Backend: http://localhost:8000
echo API Endpoint: http://localhost:8000/health
echo WebSocket: ws://localhost:8000/ws/run/{id}
echo.
echo Press Ctrl+C to stop the server
echo ========================================
echo.

cd backend
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
