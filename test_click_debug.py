#!/usr/bin/env python3
"""
测试用例：诊断 pyautogui.click 在 PyQt 中不触发点击事件的问题
测试多种点击方式，每次 moveTo 前重新校准窗口位置
"""

import sys
import time
import subprocess
import threading
from pathlib import Path
from datetime import datetime

try:
    import pyautogui
    import pygetwindow as gw
except ImportError:
    print("请先安装依赖: pip install pyautogui pygetwindow")
    sys.exit(1)

# 配置
pyautogui.FAILSAFE = True  # 启用安全模式，鼠标移到屏幕角落会抛出异常
pyautogui.PAUSE = 0.1  # 每个操作之间的默认暂停时间

# 存储相对坐标（相对于窗口客户区的坐标）
RELATIVE_X = None
RELATIVE_Y = None

# 标题栏高度（Windows 标准标题栏高度约为 30-40 像素）
TITLE_BAR_HEIGHT = 35


def find_gui_window(max_retries=10, retry_delay=1):
    """查找 GUI 窗口"""
    print("查找 GUI 窗口...")
    for i in range(max_retries):
        # 尝试多种可能的窗口标题
        for title_pattern in ["LLM Interceptor", "流量查看器", "gui_viewer"]:
            windows = gw.getWindowsWithTitle(title_pattern)
            if windows:
                window = windows[0]
                print(f"  ✓ 找到窗口 (尝试 {i+1}/{max_retries}): {window.title}")
                return window
        print(f"  等待窗口出现... (尝试 {i+1}/{max_retries})")
        time.sleep(retry_delay)
    
    print("  ✗ 未找到 GUI 窗口")
    print("  可用窗口列表:")
    for title in gw.getAllTitles():
        if title.strip():
            print(f"    - {title}")
    return None


def get_calibrated_coordinates():
    """
    重新获取窗口位置并计算屏幕绝对坐标
    解决拖动窗口后坐标不准的问题
    注意：相对坐标是相对于窗口客户区（不包括标题栏白边）
    """
    global RELATIVE_X, RELATIVE_Y
    
    if RELATIVE_X is None or RELATIVE_Y is None:
        raise ValueError("相对坐标未设置，请先设置 RELATIVE_X 和 RELATIVE_Y")
    
    # 重新获取窗口当前位置
    window = find_gui_window(max_retries=3)
    if not window:
        raise RuntimeError("无法找到 GUI 窗口")
    
    # 计算屏幕绝对坐标（加上标题栏高度，因为相对坐标是相对于客户区的）
    # window.top 是窗口最顶部（包括标题栏白边）
    # 客户区实际从 window.top + TITLE_BAR_HEIGHT 开始
    screen_x = window.left + RELATIVE_X
    screen_y = window.top + TITLE_BAR_HEIGHT + RELATIVE_Y
    
    return screen_x, screen_y, window


def move_to_target(duration=0.3):
    """
    移动到目标位置，每次都会重新校准窗口位置
    自动加上标题栏高度偏移
    """
    screen_x, screen_y, window = get_calibrated_coordinates()
    print(f"   校准后坐标: 窗口({window.left}, {window.top}) + 标题栏({TITLE_BAR_HEIGHT}) + 相对({RELATIVE_X}, {RELATIVE_Y}) = 屏幕({screen_x}, {screen_y})")
    pyautogui.moveTo(screen_x, screen_y, duration=duration)
    return screen_x, screen_y, window


def test_click_methods():
    """测试多种点击方式"""
    print(f"\n========================================")
    print(f"测试点击: 相对坐标 ({RELATIVE_X}, {RELATIVE_Y})")
    print(f"========================================")
    
    # 先移动鼠标到目标位置（校准后）
    print("\n1. 移动鼠标到目标位置（已校准）...")
    screen_x, screen_y, window = move_to_target(duration=0.5)
    print(f"   当前鼠标位置: {pyautogui.position()}")
    time.sleep(0.5)
    
    # 测试方法1: 普通点击
    print("\n2. 方法1: 普通 click()")
    input("   按 Enter 执行普通 click()...")
    move_to_target(duration=0.2)
    pyautogui.click()
    print("   ✓ 已执行")
    time.sleep(1)
    
    # 测试方法2: 指定坐标的点击（重新校准）
    print("\n3. 方法2: click(x, y) 指定坐标（重新校准）")
    input("   按 Enter 执行 click(x, y)...")
    screen_x, screen_y, _ = get_calibrated_coordinates()
    pyautogui.click(screen_x, screen_y)
    print(f"   ✓ 已执行 click({screen_x}, {screen_y})")
    time.sleep(1)
    
    # 测试方法3: 鼠标按下+释放（模拟真实点击）
    print("\n4. 方法3: mouseDown() + mouseUp()")
    input("   按 Enter 执行 mouseDown + mouseUp...")
    move_to_target(duration=0.2)
    pyautogui.mouseDown()
    time.sleep(0.1)
    pyautogui.mouseUp()
    print("   ✓ 已执行")
    time.sleep(1)
    
    # 测试方法4: 双击
    print("\n5. 方法4: doubleClick()")
    input("   按 Enter 执行 doubleClick()...")
    move_to_target(duration=0.2)
    pyautogui.doubleClick()
    print("   ✓ 已执行")
    time.sleep(1)
    
    # 测试方法5: 先激活窗口再点击
    print("\n6. 方法5: 先激活窗口再点击")
    input("   按 Enter 执行（窗口已激活）...")
    screen_x, screen_y, window = get_calibrated_coordinates()
    window.activate()
    time.sleep(0.3)
    move_to_target(duration=0.2)
    pyautogui.click()
    print("   ✓ 已执行")
    time.sleep(1)
    
    # 测试方法6: 使用 duration 参数
    print("\n7. 方法6: click(duration=0.5) 长按")
    input("   按 Enter 执行长按点击...")
    move_to_target(duration=0.2)
    pyautogui.click(duration=0.5)
    print("   ✓ 已执行")
    time.sleep(1)
    
    # 测试方法7: 左键点击（显式指定）
    print("\n8. 方法7: click(button='left') 显式指定左键")
    input("   按 Enter 执行显式左键点击...")
    move_to_target(duration=0.2)
    pyautogui.click(button='left')
    print("   ✓ 已执行")
    time.sleep(1)
    
    # 测试方法8: 多次点击
    print("\n9. 方法8: 连续3次点击")
    input("   按 Enter 执行连续3次点击...")
    for i in range(3):
        move_to_target(duration=0.1)
        pyautogui.click()
        time.sleep(0.2)
    print("   ✓ 已执行")
    time.sleep(1)


def test_pyqt_specific():
    """针对 PyQt 的特殊测试"""
    print(f"\n========================================")
    print(f"PyQt 专用测试: 相对坐标 ({RELATIVE_X}, {RELATIVE_Y})")
    print(f"========================================")
    
    # 测试方法A: 窗口前置 + 点击
    print("\nA. 窗口前置 + 点击")
    input("   按 Enter 执行...")
    screen_x, screen_y, window = get_calibrated_coordinates()
    print("   尝试窗口前置...")
    window.activate()
    time.sleep(0.3)
    move_to_target(duration=0.2)
    pyautogui.click()
    print("   ✓ 已执行")
    time.sleep(1)
    
    # 测试方法B: 模拟真实用户行为（移动轨迹）
    print("\nB. 模拟真实用户行为")
    input("   按 Enter 执行...")
    screen_x, screen_y, window = get_calibrated_coordinates()
    window.activate()
    time.sleep(0.2)
    # 从当前位置平滑移动到目标
    current_x, current_y = pyautogui.position()
    print(f"   从 ({current_x}, {current_y}) 移动到 ({screen_x}, {screen_y})")
    move_to_target(duration=1.0)
    pyautogui.click()
    print("   ✓ 已执行")
    time.sleep(1)
    
    # 测试方法C: 使用 win32gui 发送消息（Windows 专用）
    print("\nC. 使用 win32gui 发送点击消息（Windows API）")
    try:
        import win32gui
        import win32con
        import win32api
        
        input("   按 Enter 执行...")
        screen_x, screen_y, window = get_calibrated_coordinates()
        hwnd = window._hWnd
        print(f"   窗口句柄: {hwnd}")
        print(f"   发送 WM_LBUTTONDOWN 和 WM_LBUTTONUP 消息...")
        
        # 将屏幕坐标转换为窗口客户区坐标
        client_x = RELATIVE_X
        client_y = RELATIVE_Y
        lParam = win32api.MAKELONG(client_x, client_y)
        
        win32gui.SendMessage(hwnd, win32con.WM_LBUTTONDOWN, win32con.MK_LBUTTON, lParam)
        time.sleep(0.1)
        win32gui.SendMessage(hwnd, win32con.WM_LBUTTONUP, 0, lParam)
        print("   ✓ 已执行")
    except ImportError:
        print("   未安装 pywin32，跳过此测试")
    time.sleep(1)


def test_drag_scenario():
    """测试拖动窗口后的点击准确性"""
    print(f"\n========================================")
    print(f"拖动窗口后点击测试")
    print(f"========================================")
    print("\n此测试模拟拖动窗口后的场景")
    print("请在测试过程中手动拖动 GUI 窗口，然后按 Enter 继续")
    
    for i in range(3):
        print(f"\n--- 第 {i+1}/3 次测试 ---")
        input("   拖动窗口到新位置，然后按 Enter...")
        
        # 重新校准并点击
        print("   重新校准窗口位置...")
        screen_x, screen_y, window = get_calibrated_coordinates()
        print(f"   窗口新位置: ({window.left}, {window.top})")
        print(f"   计算屏幕坐标: ({screen_x}, {screen_y})")
        
        move_to_target(duration=0.3)
        input("   按 Enter 执行点击...")
        pyautogui.click()
        print("   ✓ 已点击")
        time.sleep(0.5)


def main():
    global RELATIVE_X, RELATIVE_Y
    
    print("========================================")
    print("点击事件诊断测试（带实时校准）")
    print("========================================")
    print("\n此测试将在每次 moveTo 前重新校准窗口位置")
    print("解决拖动 GUI 后点击不准的问题\n")
    
    # 查找窗口
    window = find_gui_window()
    if not window:
        print("\n✗ 无法找到 GUI 窗口，测试中止")
        return False
    
    # 激活窗口
    print("\n激活窗口...")
    window.activate()
    time.sleep(0.5)
    
    # 获取窗口信息
    client_height = window.height - TITLE_BAR_HEIGHT
    print(f"窗口位置: ({window.left}, {window.top})")
    print(f"窗口总高度: {window.height} (含标题栏)")
    print(f"客户区高度: {client_height} (不含标题栏)")
    print(f"标题栏高度: {TITLE_BAR_HEIGHT}")
    
    # 让用户输入要点击的相对坐标（相对于客户区，不包括标题栏）
    print("\n请输入要测试点击的坐标（相对于窗口客户区，不包括标题栏白边）：")
    try:
        RELATIVE_X = int(input(f"  X 坐标 (0-{window.width}): ") or "100")
        RELATIVE_Y = int(input(f"  Y 坐标 (0-{client_height}): ") or "50")
    except ValueError:
        print("输入无效，使用默认值 (100, 50)")
        RELATIVE_X, RELATIVE_Y = 100, 50
    
    print(f"\n已设置相对坐标: ({RELATIVE_X}, {RELATIVE_Y})")
    print("注意：此坐标是相对于窗口客户区（标题栏下方）的坐标")
    print("每次移动前都会重新获取窗口位置并加上标题栏偏移进行校准\n")
    
    # 执行测试
    try:
        test_click_methods()
        test_pyqt_specific()
        test_drag_scenario()
    except KeyboardInterrupt:
        print("\n\n测试被中断")
    except Exception as e:
        print(f"\n✗ 测试出错: {e}")
        import traceback
        traceback.print_exc()
    
    print("\n========================================")
    print("测试完成")
    print("========================================")
    print("\n请根据测试结果，找出哪种点击方式能正确触发 PyQt 点击事件")
    
    return True


if __name__ == "__main__":
    main()
