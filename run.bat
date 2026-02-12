@echo off
echo ============================================
echo College Scraper - Quick Run Script
echo ============================================
echo.

REM Check if virtual environment exists and activate it
if exist venv\Scripts\activate.bat (
    echo Activating virtual environment...
    call venv\Scripts\activate.bat
    echo.
)

REM Run the scraper
echo Starting College Scraper...
echo Press Ctrl+C to stop at any time
echo Progress will be saved automatically
echo.
python main.py

echo.
echo ============================================
echo Scraping Complete!
echo ============================================
echo.
echo Check the 'output' folder for Excel files
echo Check the 'logs' folder for detailed logs
echo.
pause
