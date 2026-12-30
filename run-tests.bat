@echo off
cd /d "%~dp0"
title ANPR - tests
powershell -NoProfile -Command "cmd /c '.venv\Scripts\python.exe -m pytest 2>&1' | Tee-Object -FilePath tests-log.txt"
echo.
pause
