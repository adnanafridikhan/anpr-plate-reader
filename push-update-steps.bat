@echo off
cd /d "%~dp0"
call .venv\Scripts\activate.bat
python -m pytest -q
if errorlevel 1 goto failed
git add -A
git status --short
git commit -m "Add UAE plate format check, retry with margins for plate-only pictures, tests and results"
git push
git log -1 --format="author: %%an <%%ae>"
echo === finished ===
goto end
:failed
echo TESTS FAILED - nothing was pushed
:end
