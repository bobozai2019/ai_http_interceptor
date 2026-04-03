@echo off
chcp 65001 >nul 2>&1
cd /d "%~dp0"

echo ========================================
echo LLM Interceptor - Complete Startup
echo ========================================
echo.

echo Starting Interceptor...
start "Interceptor" mitmdump -s interception_script.py -p 8082 --set ssl_insecure=true

timeout /t 3 /nobreak >nul

echo Starting GUI Viewer...
start "GUI Viewer" python gui_viewer.py

timeout /t 2 /nobreak >nul

echo Running Auto Test...
python test_gui.py

echo.
echo ========================================
echo Startup Complete!
echo - Interceptor: Port 8082
echo - GUI Viewer: Real-time display
echo - Auto Test: Generating test requests
echo ========================================
echo.
echo Note:
echo - Interceptor and GUI windows will run together
echo - Auto test will generate 4 requests to logs
echo - GUI will auto-refresh to show new data
echo - Close this window to stop all processes
echo ========================================
pause
