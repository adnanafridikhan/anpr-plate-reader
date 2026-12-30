@echo off
cd /d "%~dp0"
title ANPR - one-time setup
echo Setting up (about 3 to 5 minutes, one time). Please wait...
powershell -NoProfile -Command "cmd /c 'setup-steps.bat 2>&1' | Tee-Object -FilePath setup-log.txt"
echo.
echo Done. Check setup-log.txt for "RESULT: OK".
pause
