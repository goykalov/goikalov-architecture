@echo off
setlocal
cd /d "%~dp0"
set "PY=python"
if exist "..\python_embeded\python.exe" set "PY=..\python_embeded\python.exe"
where py >nul 2>nul
if not errorlevel 1 if "%PY%"=="python" set "PY=py"
if not defined COMFY_PORT set "COMFY_PORT=8188"
echo Open ComfyUI locally first. No model downloads are started.
set /p "COMFY_PORT=Local ComfyUI port [default 8188]: "
"%PY%" -s tools\run.py check
if errorlevel 1 goto failed
echo.
echo 1. Local edit from bundled images, no weights required
echo 2. Project depth edges, no weights required
echo 3. Regenerate the SD pair and composite
echo 4. FLUX.2 appearance study
echo 5. SD control pass with depth disabled
echo 6. Exit
choice /c 123456 /n /m "Select 1-6: "
if errorlevel 6 exit /b 0
if errorlevel 5 (set "TASK=no_depth") else if errorlevel 4 (set "TASK=flux") else if errorlevel 3 (set "TASK=pair") else if errorlevel 2 (set "TASK=plates") else set "TASK=local"
"%PY%" -s tools\run.py %TASK%
if errorlevel 1 goto failed
echo Job complete. See the runs folder above.
pause
exit /b 0
:failed
echo Check your local server, port, Python and the selected model files.
pause
exit /b 1
