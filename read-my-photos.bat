@echo off
cd /d "%~dp0"
title Read my photos
powershell -NoProfile -Command "cmd /c 'read-my-photos-steps.bat 2>&1' | Tee-Object -FilePath photos-log.txt"
pause
