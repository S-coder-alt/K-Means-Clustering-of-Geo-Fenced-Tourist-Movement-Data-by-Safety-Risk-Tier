@echo off
TITLE Run Verification Test Suite (INT 396)
COLOR 0E

:: Detect Python executable
set PYTHON_CMD=python
if exist "%LOCALAPPDATA%\Programs\Python\Python312\python.exe" (
    set PYTHON_CMD="%LOCALAPPDATA%\Programs\Python\Python312\python.exe"
)

%PYTHON_CMD% test_pipeline.py
pause
