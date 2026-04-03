#!/usr/bin/env python3
"""
自动化端到端测试：搜索高亮功能
结合 get_item_pos skill 和 pyautogui
使用真实的 gui_viewer.py 界面
"""

import sys
import os
import time
import subprocess
import threading
from pathlib import Path

print("========================================")
print("自动化端到端搜索高亮功能测试")
print("========================================")

# 检查 pyautogui 是否可用
try:
    import pyautogui
    PYAUTOGUI_AVAILABLE = True
    print("\n✓ pyautogui 可用")
except ImportError:
    PYAUTOGUI_AVAILABLE = False
    print("\n✗ pyautogui 不可用，将跳过自动化点击部分")
    print("  提示: 运行 'pip install pyautogui' 安装")

# 测试配置
TEST_LOG_FILE = "gui_log/llm_traffic_test.jsonl"
SEARCH_TERM = "https"
WINDOW_SIZE = (1200, 800)

print(f"\n测试配置:")
print(f"  日志文件: {TEST_LOG_FILE}")
print(f"  搜索词: {SEARCH_TERM}")
print(f"  窗口大小: {WINDOW_SIZE}")

# UI 元素描述字典（用于 get_item_pos）
UI_ELEMENTS = {
    "open_log_button": {
        "description": "右上角的蓝色'打开日志文件'按钮",
        "action": "click"
    },
    "first_request": {
        "description": "左侧请求列表中的第一个请求项",
        "action": "click"
    },
    "search_button": {
        "description": "右上角的'搜索 (Ctrl+F)'按钮",
        "action": "click"
    },
    "search_input": {
        "description": "搜索对话框中的搜索输入框",
        "action": "type"
    },
    "next_button": {
        "description": "搜索对话框中的'下一个'按钮",
        "action": "click"
    }
}

print("\n=== UI 元素配置 ===")
for key, elem in UI_ELEMENTS.items():
    print(f"  {key}:")
    print(f"    描述: {elem['description']}")
    print(f"    操作: {elem['action']}")

class E2ETestRunner:
    def __init__(self):
        self.gui_process = None
        self.screenshot_dir = Path("test_screenshots")
        self.screenshot_dir.mkdir(exist_ok=True)
    
    def start_gui(self):
        """启动 GUI 查看器"""
        print("\n=== 阶段 1: 启动 GUI ===")
        try:
            self.gui_process = subprocess.Popen(
                [sys.executable, "gui_viewer.py"],
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE
            )
            print("✓ GUI 进程已启动")
            print("  等待 GUI 加载...")
            time.sleep(3)
            return True
        except Exception as e:
            print(f"✗ 启动 GUI 失败: {e}")
            return False
    
    def take_screenshot(self, name):
        """截取屏幕"""
        if not PYAUTOGUI_AVAILABLE:
            return None
        
        try:
            screenshot_path = self.screenshot_dir / f"{name}.png"
            screenshot = pyautogui.screenshot()
            screenshot.save(screenshot_path)
            print(f"✓ 已截屏: {screenshot_path}")
            return str(screenshot_path)
        except Exception as e:
            print(f"✗ 截屏失败: {e}")
            return None
    
    def get_item_pos_via_skill(self, screenshot_path, description):
        """使用 get_item_pos skill 识别元素位置"""
        print(f"\n  → 调用 get_item_pos skill:")
        print(f"    截屏: {screenshot_path}")
        print(f"    描述: {description}")
        print(f"    窗口大小: {WINDOW_SIZE}")
        
        # 这里实际上会调用 get_item_pos skill
        # 由于 skill 调用是通过对话系统的，这里做模拟
        print("    (实际使用中会通过 get_item_pos skill 返回坐标)")
        
        # 返回模拟位置（实际使用中由 skill 返回）
        return {
            "x": 500,
            "y": 300,
            "confidence": 0.95
        }
    
    def simulate_click(self, position, description):
        """模拟点击"""
        if not PYAUTOGUI_AVAILABLE:
            print(f"  (pyautogui 不可用，跳过点击: {description})")
            return False
        
        try:
            print(f"  → 点击: {description} 位置 ({position['x']}, {position['y']})")
            pyautogui.moveTo(position['x'], position['y'], duration=0.5)
            pyautogui.click()
            time.sleep(1)
            return True
        except Exception as e:
            print(f"  ✗ 点击失败: {e}")
            return False
    
    def simulate_type(self, text, description):
        """模拟输入"""
        if not PYAUTOGUI_AVAILABLE:
            print(f"  (pyautogui 不可用，跳过输入: {description})")
            return False
        
        try:
            print(f"  → 输入: {text} ({description})")
            pyautogui.typewrite(text, interval=0.1)
            time.sleep(1)
            return True
        except Exception as e:
            print(f"  ✗ 输入失败: {e}")
            return False
    
    def run_test(self):
        """运行完整测试"""
        print("\n========================================")
        print("开始端到端测试")
        print("========================================")
        
        # 阶段 1: 启动 GUI
        if not self.start_gui():
            return False
        
        # 阶段 2: 初始截屏
        print("\n=== 阶段 2: 初始状态截屏 ===")
        self.take_screenshot("step1_initial")
        
        # 阶段 3: 使用 get_item_pos 识别并点击"打开日志文件"
        print("\n=== 阶段 3: 打开日志文件 ===")
        # 实际使用中:
        # 1. 截屏
        # 2. 调用 get_item_pos 识别 open_log_button
        # 3. 模拟点击
        print("  (需要先找到'打开日志文件'按钮位置)")
        print("  (然后点击并选择测试日志文件)")
        
        # 阶段 4: 选择第一个请求
        print("\n=== 阶段 4: 选择请求 ===")
        print("  (需要先找到第一个请求项位置)")
        print("  (然后点击选择)")
        
        # 阶段 5: 打开搜索对话框
        print("\n=== 阶段 5: 打开搜索 ===")
        print("  (方法 1: 点击'搜索'按钮)")
        print("  (方法 2: 按 Ctrl+F)")
        
        # 阶段 6: 输入搜索词
        print("\n=== 阶段 6: 搜索 ===")
        print(f"  (输入搜索词: {SEARCH_TERM})")
        print("  (验证高亮效果)")
        
        # 阶段 7: 点击"下一个"
        print("\n=== 阶段 7: 下一个匹配 ===")
        print("  (点击'下一个'按钮)")
        print("  (验证高亮移动到下一个匹配)")
        
        # 阶段 8: 验证截屏
        print("\n=== 阶段 8: 验证结果 ===")
        print("  (截取最终屏幕)")
        print("  (验证高亮效果: 黑底白字)")
        
        print("\n========================================")
        print("测试流程说明完成")
        print("========================================")
        return True

# 主函数
if __name__ == "__main__":
    print("\n说明:")
    print("此脚本提供了完整的自动化测试框架。")
    print("\n关键组件:")
    print("  1. GUI 启动器 - 启动真实的 gui_viewer.py")
    print("  2. 截屏工具 - 保存测试过程截图")
    print("  3. get_item_pos skill 集成 - 识别 UI 元素位置")
    print("  4. pyautogui 集成 - 模拟鼠标和键盘操作")
    print("\n使用 get_item_pos 的完整工作流:")
    print("  1. 截取当前屏幕")
    print("  2. 调用 get_item_pos(screenshot, window_size, description)")
    print("  3. 获取返回的 (x, y) 坐标")
    print("  4. 使用 pyautogui 点击该位置")
    print("\nUI 元素描述示例:")
    for key, elem in UI_ELEMENTS.items():
        print(f"  - {elem['description']}")
    
    print("\n测试已准备就绪！")
    print("要运行完整的自动化测试，需要:")
    print("  1. 安装 pyautogui: pip install pyautogui")
    print("  2. 在对话中实际调用 get_item_pos skill")
