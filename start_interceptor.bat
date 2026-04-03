@echo off
chcp 65001 >nul 2>&1

cd /d "%~dp0"

echo ========================================
echo LLM Interceptor - Interceptor Startup
echo ========================================
echo.
echo Current directory: %CD%
echo Starting mitmproxy proxy...
echo Listening port: 8082
echo Interception script: interception_script.py
echo.

mitmdump -s interception_script.py -p 8082 --set ssl_insecure=true

pause
