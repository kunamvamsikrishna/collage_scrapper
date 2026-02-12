@echo off
echo ============================================
echo College Scraper - Installation Script
echo ============================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python 3.8 or higher from python.org
    pause
    exit /b 1
)

echo Python found!
python --version
echo.

REM Create virtual environment (optional but recommended)
echo Creating virtual environment...
python -m venv venv
if errorlevel 1 (
    echo Warning: Could not create virtual environment
    echo Continuing with global Python installation...
) else (
    echo Virtual environment created successfully!
    echo Activating virtual environment...
    call venv\Scripts\activate.bat
)
echo.

REM Check if uv is installed
echo Checking for uv package installer...
uv --version >nul 2>&1
if errorlevel 1 (
    echo uv not found. Installing uv...
    pip install uv
    if errorlevel 1 (
        echo ERROR: Failed to install uv
        echo Falling back to pip...
        goto use_pip
    )
)

REM Install dependencies using uv
echo Installing required packages with uv (fast!)...
echo This may take a few minutes...
echo.
uv pip install -r requirements.txt

if errorlevel 1 (
    echo.
    echo ERROR: Failed to install dependencies with uv
    echo Trying with regular pip...
    goto use_pip
)
goto install_success

:use_pip
echo Using pip to install packages...
pip install -r requirements.txt
if errorlevel 1 (
    echo.
    echo ERROR: Failed to install dependencies
    echo Please check your internet connection and try again
    pause
    exit /b 1
)

:install_success

echo.
echo ============================================
echo Installation Complete!
echo ============================================
echo Packages installed successfully using uv!
echo.
echo Next steps:
echo 1. Review config.py (already configured for CollegeDunia)
echo 2. Run test: python test_scraper.py
echo 3. Run full scraper: python main.py
echo.
echo Note: If you created a virtual environment,
echo activate it with: venv\Scripts\activate
echo.
pause
