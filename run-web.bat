@echo off
cd /d "%~dp0"
title ANPR - web page (close this window to stop)
start "" /b powershell -NoProfile -Command "Start-Sleep 6; Start-Process http://127.0.0.1:8000"
.venv\Scripts\python.exe -m uvicorn anpr.server:app --host 127.0.0.1 --port 8000
pause
