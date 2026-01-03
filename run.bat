@echo off
SETLOCAL
set "VENV_PATH=%~dp0.venv"

if not exist "%VENV_PATH%" (
    echo Virtual environment not found. Creating one...
    python -m venv .venv
    if %ERRORLEVEL% neq 0 (
        echo Failed to create virtual environment. Please ensure Python is installed.
        pause
        exit /b 1
    )
    echo Installing dependencies...
    "%VENV_PATH%\Scripts\python.exe" -m pip install -r requirements.txt
)

echo Starting UnHanger...
"%VENV_PATH%\Scripts\python.exe" main.py
if %ERRORLEVEL% neq 0 (
    echo Application exited with error code %ERRORLEVEL%.
    pause
)
ENDLOCAL
