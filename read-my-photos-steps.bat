@echo off
cd /d "%~dp0"
call .venv\Scripts\activate.bat
python -m anpr.cli my_photos
echo === finished ===
