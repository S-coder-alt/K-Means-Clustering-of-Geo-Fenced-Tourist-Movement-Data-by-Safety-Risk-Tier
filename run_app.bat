@echo off
TITLE Geo-Fenced Tourist Risk Segmentation Dashboard (INT 396)
COLOR 0B

echo =========================================================================
echo    K-Means Clustering of Geo-Fenced Tourist Movement by Safety-Risk Tier
echo                      INT 396 Unsupervised Learning CA
echo =========================================================================
echo.

:: Detect Python executable
set PYTHON_CMD=python
if exist "%LOCALAPPDATA%\Programs\Python\Python312\python.exe" (
    set PYTHON_CMD="%LOCALAPPDATA%\Programs\Python\Python312\python.exe"
)

cd /d "%~dp0"

echo Checking dependencies and datasets...
if not exist "data\processed\clustered_zones.csv" (
    %PYTHON_CMD% run_pipeline.py
) else if not exist "models\inference_params.json" (
    %PYTHON_CMD% run_pipeline.py
) else (
    echo Processed datasets and models found. Skipping pipeline re-run.
)

echo.
echo Launching Interactive Web Dashboard on http://127.0.0.1:5000...
echo Opening browser in 3 seconds...
start http://127.0.0.1:5000

%PYTHON_CMD% app.py
pause
