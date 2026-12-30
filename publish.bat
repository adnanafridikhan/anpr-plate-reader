@echo off
cd /d "%~dp0"
title ANPR - push to GitHub
powershell -NoProfile -Command "cmd /c 'publish-steps.bat 2>&1' | Tee-Object -FilePath publish-log.txt"
echo.
pause
