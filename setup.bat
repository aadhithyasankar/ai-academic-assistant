@echo off
REM AI Academic Assistant - Setup Script for Windows

echo.
echo ========================================
echo AI Academic Assistant - Setup
echo ========================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python 3.8+ from https://www.python.org/
    pause
    exit /b 1
)

echo [1/5] Creating virtual environment...
python -m venv venv
if %errorlevel% neq 0 (
    echo ERROR: Failed to create virtual environment
    pause
    exit /b 1
)

echo [2/5] Activating virtual environment...
call venv\Scripts\activate.bat
if %errorlevel% neq 0 (
    echo ERROR: Failed to activate virtual environment
    pause
    exit /b 1
)

echo [3/5] Installing dependencies...
pip install --upgrade pip
pip install -r requirements.txt
if %errorlevel% neq 0 (
    echo ERROR: Failed to install dependencies
    pause
    exit /b 1
)

echo [4/5] Creating configuration file...
if not exist .env (
    copy .env.example .env
    echo Created .env file - please edit with your configuration
)

echo [5/5] Creating directories...
if not exist uploads mkdir uploads
if not exist data mkdir data

echo.
echo ========================================
echo Setup completed successfully!
echo ========================================
echo.
echo Next steps:
echo 1. Edit .env file with your OpenAI API key
echo 2. Run: venv\Scripts\activate.bat
echo 3. Run: python run.py
echo 4. Open: http://localhost:5000
echo.
pause
