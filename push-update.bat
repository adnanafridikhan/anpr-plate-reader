@echo off
cd /d "%~dp0"
title ANPR - tests and push
powershell -NoProfile -Command "cmd /c 'push-update-steps.bat 2>&1' | Tee-Object -FilePath update-log.txt"
pause
