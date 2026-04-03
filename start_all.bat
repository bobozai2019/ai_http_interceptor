@echo off
chcp 65001 >nul 2>&1
cd /d "%~dp0"

echo ========================================
echo LLM Interceptor - Complete Startup Script
echo ========================================
echo.

echo [1/2] Starting Interceptor...
start "Interceptor" cmd /c "mitmdump -s interception_script.py -p 8082 --set ssl_insecure=true"

timeout /t 3 /nobreak >nul

echo [2/2] Starting GUI Viewer...
start "GUI Viewer" cmd /c "python gui_viewer.py"

timeout /t 2 /nobreak >nul


echo.
echo ========================================
echo Startup Complete!
echo - Interceptor: Port 8082
echo - GUI Viewer: Real-time traffic display
echo - Auto Test: Generating test requests
echo ========================================
echo.
echo Tips:
echo - Interceptor and GUI windows will run simultaneously
echo - Auto test will generate 4 requests to logs
echo - GUI will automatically refresh to show new data
echo - Closing this window will stop all processes
echo ========================================
pause
