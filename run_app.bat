@echo off
title NetSage AI - Network Troubleshooting Assistant
echo ======================================================================
echo           NETSAGE AI - ONE-CLICK LAUNCHER (WINDOWS)
echo ======================================================================
echo.

:: Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python is not found in PATH!
    echo Please install Python 3.9+ from https://www.python.org/
    pause
    exit /b 1
)

echo [1/2] Checking and installing required dependencies...
pip install -r requirements.txt --quiet --disable-pip-version-check

echo.
echo [2/2] Starting NetSage AI Streamlit Dashboard...
echo The dashboard will automatically open in your web browser.
echo Press Ctrl+C in this window to stop the server when done.
echo.
streamlit run app.py

pause
