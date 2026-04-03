@echo off
chcp 65001 >nul
echo ============================================================
echo LLM Interceptor 完整启动
echo ============================================================
echo.

:: 检查 mitmdump 是否已安装
where mitmdump >nul 2>&1
if %errorlevel% neq 0 (
    echo [错误] mitmdump 未安装或不在 PATH 中
    echo 请运行: pip install mitmproxy
    pause
    exit /b 1
)

:: 检查拦截脚本是否存在
if not exist "interception_script.py" (
    echo [错误] interception_script.py 不存在
    pause
    exit /b 1
)

:: 创建日志目录
if not exist "gui_log" mkdir gui_log

echo [1/2] 启动 mitmdump 拦截器...
echo       代理地址: 127.0.0.1:8080
echo       日志目录: gui_log/
echo.
start "LLM Interceptor - mitmdump" mitmdump -s interception_script.py --set block_global=false

:: 等待 mitmdump 启动
timeout /t 2 >nul

echo [2/2] 启动 GUI 查看器...
echo.
start "LLM Interceptor - GUI" python gui_viewer.py

echo.
echo ============================================================
echo 启动完成！
echo ============================================================
echo.
echo 📌 使用说明:
echo    1. 配置应用程序使用代理: 127.0.0.1:8080
echo    2. 首次使用需要安装 mitmproxy 证书
echo       证书位置: %%USERPROFILE%%\.mitmproxy\mitmproxy-ca-cert.pem
echo    3. GUI 会自动监控日志文件变化
echo.
echo 💡 测试命令:
echo    python test_e2e_full.py
echo.
pause
