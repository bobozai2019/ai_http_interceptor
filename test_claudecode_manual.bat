@echo off
chcp 65001 >nul 2>&1
echo ========================================
echo ClaudeCode Extensions 测试
echo ========================================
echo.

echo 测试1: 列出当前目录文件
echo 请列出当前目录的所有文件和文件夹
echo.

echo 测试2: 读取文件内容  
echo 请读取interception_script.py文件的内容
echo.

echo 测试3: 运行Python代码
echo 请运行这段Python代码并显示结果：
echo import os
echo print(f"当前目录: {os.getcwd()}")
echo.

echo 测试4: 查看Git状态
echo 请查看当前Git仓库的状态
echo.

echo ========================================
echo 测试完成，请检查日志文件
echo 日志位置: gui_log\llm_traffic_*.jsonl
echo ========================================
pause