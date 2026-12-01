@echo off
TITLE Run Unsupervised K-Means Pipeline (INT 396)
COLOR 0A

:: Detect Python executable
set PYTHON_CMD=python
if exist "%LOCALAPPDATA%\Programs\Python\Python312\python.exe" (
    set PYTHON_CMD="%LOCALAPPDATA%\Programs\Python\Python312\python.exe"
)

%PYTHON_CMD% run_pipeline.py
pause
