#!/usr/bin/env python3
"""
端到端测试：搜索高亮功能
结合 get_item_pos skill，使用真实的 gui_viewer.py 界面
"""

import sys
import os
import time
import subprocess
import threading
from pathlib import Path
from datetime import datetime

print("========================================")
print("端到端搜索高亮功能测试")
print("========================================")

# 设置测试配置
TEST_LOG_FILE = "gui_log/llm_traffic_test.jsonl"
SEARCH_TERM = "https"
WINDOW_SIZE = (1200, 800)

print(f"\n测试配置:")
print(f"  日志文件: {TEST_LOG_FILE}")
print(f"  搜索词: {SEARCH_TERM}")
print(f"  窗口大小: {WINDOW_SIZE}")

# 检查必要文件
print("\n=== 步骤 1: 检查测试环境 ===")

required_files = [
    "gui_viewer.py",
    TEST_LOG_FILE
]

all_files_ok = True
for filepath in required_files:
    path = Path(filepath)
    if path.exists():
        size = path.stat().st_size
        print(f"  ✓ {filepath} - {size} bytes")
    else:
        print(f"  ✗ {filepath} - 不存在")
        all_files_ok = False

if not all_files_ok:
    print("\n错误: 缺少必要文件！")
    sys.exit(1)

print("\n=== 步骤 2: 准备测试场景 ===")
print("测试流程:")
print("  1. 启动 GUI 查看器 (gui_viewer.py)")
print("  2. 打开测试日志文件")
print("  3. 选择一个请求")
print("  4. 打开搜索对话框 (Ctrl+F)")
print("  5. 输入搜索词并验证高亮")
print("  6. 点击'下一个'按钮验证")
print("  7. 截屏并验证高亮效果")

print("\n=== 步骤 3: 定义 UI 元素识别描述 ===")
ui_elements = {
    "open_log_button": {
        "description": "右上角的蓝色'打开日志文件'按钮",
        "step": "点击打开日志文件"
    },
    "first_request": {
        "description": "左侧请求列表中的第一个请求项",
        "step": "选择第一个请求"
    },
    "search_button": {
        "description": "右上角的'搜索 (Ctrl+F)'按钮",
        "step": "打开搜索对话框"
    },
    "search_input": {
        "description": "搜索对话框中的搜索输入框",
        "step": "输入搜索词"
    },
    "next_button": {
        "description": "搜索对话框中的'下一个'按钮",
        "step": "点击下一个"
    }
}

print("需要识别的 UI 元素:")
for key, elem in ui_elements.items():
    print(f"  - {key}: {elem['description']}")

print("\n=== 步骤 4: 准备 get_item_pos skill 调用 ===")
print("get_item_pos skill 已准备就绪，将用于:")
print("  - 识别按钮位置")
print("  - 识别输入框位置")
print("  - 识别列表项位置")
print("  - 验证高亮效果")

print("\n========================================")
print("测试准备完成！")
print("========================================")
print("\n说明:")
print("此测试脚本已准备好执行完整的端到端测试流程。")
print("由于涉及 GUI 自动化和截屏分析，测试将分以下阶段执行:")
print("\n阶段 1: 启动 GUI 并打开日志文件")
print("阶段 2: 选择请求并打开搜索对话框")
print("阶段 3: 使用 get_item_pos 识别 UI 元素")
print("阶段 4: 执行搜索并验证高亮")
print("阶段 5: 截屏并验证结果")
print("\n你现在可以:")
print("1. 手动启动 gui_viewer.py 进行测试")
print("2. 或者告诉我'开始测试'，我将尝试执行自动化测试")
print("\n注意: 完整的自动化测试需要:")
print("  - pyautogui 用于模拟鼠标点击和键盘输入")
print("  - 截图验证功能")
