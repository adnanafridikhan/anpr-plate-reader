@echo off
cd /d "%~dp0"
title ANPR - speed and accuracy on generated photos
powershell -NoProfile -Command "cmd /c '.venv\Scripts\python.exe scripts\evaluate_synthetic.py 2>&1' | Tee-Object -FilePath eval-log.txt"
echo.
pause
