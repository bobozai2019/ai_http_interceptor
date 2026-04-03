@echo off
chcp 65001 >nul 2>&1

cd /d "%~dp0"

echo ========================================
echo LLM Interceptor 端到端测试
echo ========================================
echo.

echo [1/3] 运行单元测试...
python test_simple.py
if %errorlevel% neq 0 (
    echo 单元测试失败！
    pause
    exit /b 1
)

echo.
echo [2/3] 运行端到端测试...
echo 注意：此测试需要 mitmproxy 和 CCSWITCH
echo.
python test_e2e.py

echo.
echo [3/3] 测试完成
echo ========================================
pause
