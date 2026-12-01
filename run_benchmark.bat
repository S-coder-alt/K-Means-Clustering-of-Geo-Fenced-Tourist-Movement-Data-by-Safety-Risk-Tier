@echo off
TITLE Run SOTA Algorithmic Benchmark (INT 396)
COLOR 0D

:: Detect Python executable
set PYTHON_CMD=python
if exist "%LOCALAPPDATA%\Programs\Python\Python312\python.exe" (
    set PYTHON_CMD="%LOCALAPPDATA%\Programs\Python\Python312\python.exe"
)

%PYTHON_CMD% benchmark_sota.py
pause
