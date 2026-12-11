@echo off
echo ======================================================
echo             Starting EduGames Application
echo ======================================================
echo.

:: Ensure we are in the script's directory
cd /d "%~dp0"

:: Check if the Windows Python Launcher is available
py --version >nul 2>&1
if %errorlevel% neq 0 (
    echo Error: The Windows Python Launcher 'py' is not found.
    echo Please install Python from https://www.python.org/
    echo and ensure "Install launcher for all users" is checked.
    pause
    exit
)

echo Found Python Launcher.
echo Installing dependencies...
py -m pip install -r requirements.txt
if %errorlevel% neq 0 (
    echo.
    echo [WARNING] Dependency installation failed.
    echo.
    pause
) else (
    echo Dependencies verified.
)

echo.
echo Launching App...
py app.py

:: Keep window open if it crashes
if %errorlevel% neq 0 (
    echo.
    echo ======================================================
    echo App crashed or closed unexpectedly.
    pause
)
