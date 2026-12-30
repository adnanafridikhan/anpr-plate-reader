@echo off
cd /d "%~dp0"
if not exist .venv py -3.12 -m venv .venv
if not exist .venv python -m venv .venv
.venv\Scripts\python.exe -m pip install --upgrade pip --progress-bar off
.venv\Scripts\python.exe -m pip install -r requirements-dev.txt --progress-bar off
echo.
echo === versions ===
.venv\Scripts\python.exe --version
.venv\Scripts\python.exe -c "import onnxruntime, cv2; print('onnxruntime', onnxruntime.__version__, 'opencv', cv2.__version__)"
echo.
echo === first run: downloads two small models (about 10 MB) ===
.venv\Scripts\python.exe -m anpr.cli sample_images
if errorlevel 1 goto failed
echo RESULT: OK
goto end
:failed
echo RESULT: FAILED
:end
