@echo off
chcp 65001 >nul 2>&1
cd /d "%~dp0"
echo Starting LLM Interceptor GUI...
python gui_viewer.py
pause
