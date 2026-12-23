@echo off
setlocal EnableExtensions
title Inventory Management System - Launcher
cd /d "%~dp0"

echo ========================================================
echo   Inventory Management System (IMS) - One-Click Setup
echo ========================================================
echo.

REM 1. Ensure required folders exist
if not exist "bill" mkdir "bill"
if not exist "images" mkdir "images"

REM 2. Find or create Python virtual environment (.venv)
set "PY_EXE=%~dp0.venv\Scripts\python.exe"
set "PYW_EXE=%~dp0.venv\Scripts\pythonw.exe"

if exist "%PY_EXE%" goto :check_deps

echo [1/4] Virtual environment not found. Searching for Python...
set "SYS_PY="
where python >nul 2>&1
if not errorlevel 1 (
    set "SYS_PY=python"
) else (
    where py >nul 2>&1
    if not errorlevel 1 (
        set "SYS_PY=py -3"
    )
)

if "%SYS_PY%"=="" (
    echo [ERROR] Python is not installed or not in PATH.
    echo Please install Python 3.10+ from https://www.python.org/downloads/
    echo and check "Add Python to PATH" during installation.
    echo.
    pause
    exit /b 1
)

echo [1/4] Creating virtual environment (.venv)...
%SYS_PY% -m venv ".venv"
if errorlevel 1 (
    echo [ERROR] Failed to create virtual environment.
    echo.
    pause
    exit /b 1
)

:check_deps
echo [2/4] Checking Python dependencies (Pillow, tkinter)...
"%PY_EXE%" -c "import tkinter, sqlite3" >nul 2>&1
if errorlevel 1 (
    echo [ERROR] tkinter or sqlite3 is missing in this Python installation.
    echo Reinstall Python from https://www.python.org/downloads/ with tcl/tk enabled.
    echo.
    pause
    exit /b 1
)

"%PY_EXE%" -c "import PIL" >nul 2>&1
if errorlevel 1 (
    echo       Installing Pillow...
    "%PY_EXE%" -m pip install --upgrade pip >nul 2>&1
    "%PY_EXE%" -m pip install pillow
    if errorlevel 1 (
        echo [ERROR] Failed to install Pillow. Check your internet connection and try again.
        echo.
        pause
        exit /b 1
    )
)

REM 3. Verify required entry script exists
if not exist "login.py" (
    echo [ERROR] login.py was not found in "%~dp0".
    echo.
    pause
    exit /b 1
)

REM 4. Initialize database and default Admin account (if missing)
echo [3/4] Initializing database...
"%PY_EXE%" "create_db.py"
if errorlevel 1 (
    echo [ERROR] Database initialization failed.
    echo.
    pause
    exit /b 1
)

REM 5. Launch the Login Portal (Admin / Employee)
echo [4/4] Launching IMS Login Portal...
if exist "%PYW_EXE%" (
    start "" /D "%~dp0" "%PYW_EXE%" "%~dp0login.py"
) else (
    start "" /D "%~dp0" "%PY_EXE%" "%~dp0login.py"
)

if errorlevel 1 (
    echo [ERROR] Failed to launch login.py.
    echo.
    pause
    exit /b 1
)

exit /b 0
