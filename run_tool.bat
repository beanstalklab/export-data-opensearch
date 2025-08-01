@echo off
REM Windows batch script to run OpenSearch Export Tool

echo Starting OpenSearch Export Tool...

REM Check if Python is available
python --version >nul 2>&1
if errorlevel 1 (
    echo Python is not installed or not in PATH
    echo Please install Python 3.8 or higher
    pause
    exit /b 1
)

REM Run the tool
python run_tool.py

if errorlevel 1 (
    echo.
    echo Tool exited with error
    pause
)

echo.
echo Tool finished
pause