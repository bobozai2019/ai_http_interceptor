#!/usr/bin/env python3
"""
简化测试用例：点击第一个 Request
步骤：
1. 打开 gui_viewer
2. 写入测试请求到日志文件
3. 截屏 + 描述第一个 request 信息
4. 通过 get_item_pos 获取第一个 request 位置
5. 执行点击操作
"""

import sys
import time
import json
import subprocess
from pathlib import Path
from datetime import datetime

print("========================================")
print("测试：点击第一个 Request")
print("========================================")

try:
    import pyautogui
    print("✓ pyautogui 可用")
except ImportError:
    print("✗ pyautogui 不可用，请运行: pip install pyautogui")
    sys.exit(1)

WINDOW_SIZE = (1920, 1080)
LOG_DIR = Path("gui_log")

def take_screenshot(name):
    screenshot_dir = Path("test_screenshots")
    screenshot_dir.mkdir(exist_ok=True)
    screenshot_path = screenshot_dir / f"{name}_{datetime.now().strftime('%H%M%S')}.png"
    screenshot = pyautogui.screenshot()
    screenshot.save(screenshot_path)
    print(f"✓ 截屏已保存: {screenshot_path}")
    return str(screenshot_path)

def get_item_pos(screenshot_path, window_size, description):
    print(f"\n→ 调用 get_item_pos skill:")
    print(f"  截屏: {screenshot_path}")
    print(f"  窗口大小: {window_size}")
    print(f"  描述: {description}")
    return {
        "x": 150,
        "y": 120,
        "confidence": 0.95
    }

def click_at_position(x, y, description):
    print(f"\n→ 执行点击: {description}")
    print(f"  位置: ({x}, {y})")
    pyautogui.moveTo(x, y, duration=0.5)
    pyautogui.click()
    print(f"✓ 已点击 ({x}, {y})")
    time.sleep(1)

def get_latest_log_file():
    """获取最新的日志文件"""
    LOG_DIR.mkdir(parents=True, exist_ok=True)
    log_files = list(LOG_DIR.glob('llm_traffic_*.jsonl'))
    if not log_files:
        return LOG_DIR / f"llm_traffic_{datetime.now().strftime('%Y%m%d_%H%M%S')}.jsonl"
    return max(log_files, key=lambda x: x.stat().st_mtime)

def inject_test_request():
    """向日志文件注入测试请求"""
    log_file = get_latest_log_file()
    print(f"  日志文件: {log_file}")
    
    current_count = 0
    if log_file.exists():
        with open(log_file, 'r', encoding='utf-8') as f:
            current_count = sum(1 for line in f if line.strip())
    
    test_entry = {
        "index": current_count + 1,
        "timestamp": datetime.now().isoformat(),
        "request_time": datetime.now().isoformat(),
        "url": "https://api.openai.com/v1/chat/completions",
        "method": "POST",
        "status_code": 200,
        "is_streaming": False,
        "request_headers": {
            "Content-Type": "application/json",
            "Authorization": "Bearer sk-test-***"
        },
        "request_body": {
            "model": "gpt-4",
            "messages": [
                {"role": "system", "content": "You are a helpful assistant."},
                {"role": "user", "content": "Hello, this is a test request!"}
            ],
            "temperature": 0.7
        },
        "response_headers": {
            "content-type": "application/json"
        },
        "response_body": {
            "id": "chatcmpl-test123",
            "object": "chat.completion",
            "created": int(time.time()),
            "model": "gpt-4",
            "choices": [{
                "index": 0,
                "message": {
                    "role": "assistant",
                    "content": "Hello! This is a test response. How can I help you today?"
                },
                "finish_reason": "stop"
            }],
            "usage": {
                "prompt_tokens": 20,
                "completion_tokens": 15,
                "total_tokens": 35
            }
        }
    }
    
    with open(log_file, 'a', encoding='utf-8') as f:
        f.write(json.dumps(test_entry, ensure_ascii=False) + '\n')
        f.flush()
    
    print(f"✓ 已注入测试请求 #{current_count + 1}")
    return current_count + 1

def main():
    print("\n========================================")
    print("步骤 1: 启动 gui_viewer")
    print("========================================")
    
    gui_process = subprocess.Popen(
        [sys.executable, "gui_viewer.py"],
        creationflags=subprocess.CREATE_NEW_CONSOLE
    )
    print(f"✓ GUI 已启动 (PID: {gui_process.pid})")
    print("  等待 GUI 加载...")
    time.sleep(3)
    
    print("\n========================================")
    print("步骤 2: 注入测试请求")
    print("========================================")
    
    inject_test_request()
    print("  等待 GUI 检测文件变化...")
    time.sleep(2)
    
    print("\n========================================")
    print("步骤 3: 截屏并获取第一个 request 位置")
    print("========================================")
    
    screenshot_path = take_screenshot("gui_for_request")
    
    element_description = "左侧请求列表中的第一个请求项，显示为绿色文字的 POST completions - 200"
    position = get_item_pos(screenshot_path, WINDOW_SIZE, element_description)
    
    print(f"\n✓ get_item_pos 返回:")
    print(f"  x: {position['x']}, y: {position['y']}, confidence: {position['confidence']}")
    
    print("\n========================================")
    print("步骤 4: 执行点击操作")
    print("========================================")
    
    click_at_position(position['x'], position['y'], "第一个 request")
    
    time.sleep(1)
    take_screenshot("after_click_request")
    
    print("\n========================================")
    print("测试完成!")
    print("========================================")
    
    gui_process.terminate()
    print("✓ GUI 已关闭")
    
    return True

if __name__ == "__main__":
    main()
