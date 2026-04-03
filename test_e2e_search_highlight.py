#!/usr/bin/env python3
"""
端到端测试：搜索高亮功能
结合 get_item_pos skill 和 pyautogui
使用真实的 gui_viewer.py 界面
"""

import sys
import os
import time
import subprocess
from pathlib import Path
from datetime import datetime

print("========================================")
print("端到端搜索高亮功能测试")
print("========================================")

# 检查 pyautogui
try:
    import pyautogui
    PYAUTOGUI_AVAILABLE = True
    print("\n✓ pyautogui 可用")
except ImportError:
    PYAUTOGUI_AVAILABLE = False
    print("\n✗ pyautogui 不可用")
    print("  请运行: pip install pyautogui")
    sys.exit(1)

# 测试配置
TEST_LOG_FILE = "gui_log/llm_traffic_test.jsonl"
SEARCH_TERM = "https"
WINDOW_SIZE = (1200, 800)

print(f"\n测试配置:")
print(f"  日志文件: {TEST_LOG_FILE}")
print(f"  搜索词: {SEARCH_TERM}")
print(f"  窗口大小: {WINDOW_SIZE}")

# 确保测试日志文件存在
if not Path(TEST_LOG_FILE).exists():
    print(f"\n✗ 测试日志文件不存在: {TEST_LOG_FILE}")
    sys.exit(1)

print("\n✓ 测试日志文件存在")

class E2ESearchTest:
    def __init__(self):
        self.gui_process = None
        self.screenshot_dir = Path("test_screenshots")
        self.screenshot_dir.mkdir(exist_ok=True)
        self.test_results = []
    
    def start_gui(self):
        print("\n=== 阶段 1: 启动 GUI 查看器 ===")
        try:
            self.gui_process = subprocess.Popen(
                [sys.executable, "gui_viewer.py"],
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                creationflags=subprocess.CREATE_NEW_CONSOLE
            )
            print("✓ GUI 进程已启动")
            print("  PID:", self.gui_process.pid)
            print("  等待 GUI 加载...")
            time.sleep(5)
            return True
        except Exception as e:
            print(f"✗ 启动 GUI 失败: {e}")
            return False
    
    def take_screenshot(self, name):
        try:
            screenshot_path = self.screenshot_dir / f"{name}_{datetime.now().strftime('%H%M%S')}.png"
            screenshot = pyautogui.screenshot()
            screenshot.save(screenshot_path)
            print(f"✓ 截屏已保存: {screenshot_path}")
            return str(screenshot_path)
        except Exception as e:
            print(f"✗ 截屏失败: {e}")
            return None
    
    def find_and_click_element(self, element_name, element_description, action="click"):
        print(f"\n→ 识别并操作元素: {element_name}")
        print(f"  描述: {element_description}")
        
        screenshot_path = self.take_screenshot(f"before_{element_name}")
        if not screenshot_path:
            return False
        
        print(f"  截屏路径: {screenshot_path}")
        print(f"  窗口大小: {WINDOW_SIZE}")
        print(f"  需要识别的元素: {element_description}")
        
        print("\n  [调用 get_item_pos skill]")
        print("  输入:")
        print(f"    - 截屏: {screenshot_path}")
        print(f"    - 窗口大小: {WINDOW_SIZE}")
        print(f"    - 描述: {element_description}")
        print("\n  请使用 get_item_pos skill 识别此元素位置")
        print("  预期返回: {'x': <x>, 'y': <y>, 'confidence': <0-1>}")
        
        return {
            "screenshot": screenshot_path,
            "description": element_description,
            "window_size": WINDOW_SIZE,
            "action": action
        }
    
    def step_open_log_file(self):
        print("\n=== 步骤 2: 打开日志文件 ===")
        result = self.find_and_click_element(
            "open_log_button",
            "右上角的蓝色'打开日志文件'按钮"
        )
        if result:
            self.test_results.append({"step": "open_log", "data": result})
            print("\n  下一步:")
            print("  1. 使用 get_item_pos 获取按钮位置")
            print("  2. pyautogui.click(x, y)")
            print("  3. 在文件对话框中选择:", TEST_LOG_FILE)
        return result is not None
    
    def step_select_first_request(self):
        print("\n=== 步骤 3: 选择第一个请求 ===")
        result = self.find_and_click_element(
            "first_request",
            "左侧请求列表中的第一个请求项"
        )
        if result:
            self.test_results.append({"step": "select_request", "data": result})
            print("\n  下一步:")
            print("  1. 使用 get_item_pos 获取请求项位置")
            print("  2. pyautogui.click(x, y)")
        return result is not None
    
    def step_open_search_dialog(self):
        print("\n=== 步骤 4: 打开搜索对话框 ===")
        print("  方法: 按 Ctrl+F 快捷键")
        try:
            pyautogui.keyDown('ctrl')
            pyautogui.keyDown('f')
            pyautogui.keyUp('f')
            pyautogui.keyUp('ctrl')
            print("✓ 已发送 Ctrl+F")
            time.sleep(1)
            
            screenshot_path = self.take_screenshot("search_dialog_opened")
            self.test_results.append({"step": "open_search", "screenshot": screenshot_path})
            return True
        except Exception as e:
            print(f"✗ 打开搜索对话框失败: {e}")
            return False
    
    def step_enter_search_term(self):
        print("\n=== 步骤 5: 输入搜索词 ===")
        print(f"  搜索词: {SEARCH_TERM}")
        
        result = self.find_and_click_element(
            "search_input",
            "搜索对话框中的搜索输入框",
            action="type"
        )
        
        if result:
            self.test_results.append({"step": "enter_search", "data": result})
            print("\n  下一步:")
            print("  1. 使用 get_item_pos 获取输入框位置")
            print("  2. pyautogui.click(x, y)")
            print(f"  3. pyautogui.typewrite('{SEARCH_TERM}')")
            print("  4. 验证高亮效果（黑底白字）")
        return result is not None
    
    def step_click_next(self):
        print("\n=== 步骤 6: 点击'下一个'按钮 ===")
        result = self.find_and_click_element(
            "next_button",
            "搜索对话框中的'下一个'按钮"
        )
        if result:
            self.test_results.append({"step": "click_next", "data": result})
            print("\n  下一步:")
            print("  1. 使用 get_item_pos 获取按钮位置")
            print("  2. pyautogui.click(x, y)")
            print("  3. 验证高亮移动到下一个匹配")
        return result is not None
    
    def step_verify_highlight(self):
        print("\n=== 步骤 7: 验证高亮效果 ===")
        screenshot_path = self.take_screenshot("highlight_verification")
        if screenshot_path:
            self.test_results.append({"step": "verify", "screenshot": screenshot_path})
            print("✓ 已截屏保存高亮效果")
            print("\n  验证要点:")
            print("  - 高亮文本背景为黑色")
            print("  - 高亮文本颜色为白色")
            print("  - 字体加粗")
            return True
        return False
    
    def generate_test_report(self):
        print("\n========================================")
        print("测试报告")
        print("========================================")
        print(f"\n总步骤数: {len(self.test_results)}")
        print("\n详细结果:")
        for i, result in enumerate(self.test_results, 1):
            print(f"\n  步骤 {i}: {result['step']}")
            if 'screenshot' in result:
                print(f"    截屏: {result['screenshot']}")
            if 'data' in result:
                print(f"    数据: {result['data']}")
        
        print("\n========================================")
        print("需要 get_item_pos skill 识别的元素:")
        print("========================================")
        for result in self.test_results:
            if 'data' in result and 'description' in result['data']:
                print(f"\n  - {result['data']['description']}")
                print(f"    截屏: {result['data']['screenshot']}")
                print(f"    窗口: {result['data']['window_size']}")
    
    def run_test(self):
        print("\n========================================")
        print("开始端到端测试")
        print("========================================")
        
        if not self.start_gui():
            return False
        
        self.step_open_log_file()
        self.step_select_first_request()
        self.step_open_search_dialog()
        self.step_enter_search_term()
        self.step_click_next()
        self.step_verify_highlight()
        
        self.generate_test_report()
        
        print("\n========================================")
        print("测试执行完成")
        print("========================================")
        print("\n说明:")
        print("本测试已记录所有需要 get_item_pos skill 识别的 UI 元素。")
        print("请查看上面的测试报告，对每个元素调用 get_item_pos skill")
        print("获取坐标后，即可完成自动化点击操作。")
        
        return True
    
    def cleanup(self):
        if self.gui_process:
            print("\n正在关闭 GUI 进程...")
            self.gui_process.terminate()
            self.gui_process.wait()
            print("✓ GUI 进程已关闭")

if __name__ == "__main__":
    test = E2ESearchTest()
    try:
        test.run_test()
    finally:
        test.cleanup()
