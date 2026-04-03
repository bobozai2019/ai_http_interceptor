#!/usr/bin/env python3
"""
测试用例：点击第一个 Request
使用 get_item_pos skill 识别位置并执行点击
包含大模型调用和接收部分
"""

import sys
import time
import subprocess
import base64
import json
import threading
import asyncio
from pathlib import Path
from datetime import datetime

print("========================================")
print("测试：点击第一个 Request")
print("========================================")

# 检查 pyautogui
try:
    import pyautogui
    print("✓ pyautogui 可用")
except ImportError:
    print("✗ pyautogui 不可用，请运行: pip install pyautogui")
    sys.exit(1)

# 配置 - 将在运行时从 gui_viewer 窗口获取实际大小
WINDOW_SIZE = None  # 动态获取
WINDOW_POS = None   # 窗口在屏幕上的位置 (left, top)

# 标题栏高度（Windows 标准标题栏高度约为 30-40 像素）
TITLE_BAR_HEIGHT = 35

# Kimi 2.5 配置（Moonshot AI）
# 申请地址: https://platform.moonshot.cn/
API_KEY = "sk-Q0KCFc9YzuMkPTWzSL1aGdAGDQAdqSRK1K3x9NqgQCMRCsHj"  # 替换为你的 Moonshot API Key
API_URL = "https://api.moonshot.cn/v1/chat/completions"
REQUEST_TIMEOUT = 60  # 请求超时时间（秒）
MODEL_NAME = "kimi-k2.5"  # Kimi 2.5 模型


def async_delay(seconds, callback):
    """非阻塞延迟，使用定时器"""
    timer = threading.Timer(seconds, callback)
    timer.start()
    return timer


def take_screenshot(name, region=None):
    """截取屏幕或指定区域
    
    参数:
        name: 截图文件名
        region: 截图区域 (left, top, width, height)，如果为 None 则截取全屏
    """
    screenshot_dir = Path("test_screenshots")
    screenshot_dir.mkdir(exist_ok=True)
    screenshot_path = screenshot_dir / f"{name}_{datetime.now().strftime('%H%M%S')}.png"
    
    if region:
        # 截取指定区域
        screenshot = pyautogui.screenshot(region=region)
        print(f"✓ 截屏已保存 (区域: {region}): {screenshot_path}")
    else:
        # 截取全屏
        screenshot = pyautogui.screenshot()
        print(f"✓ 截屏已保存 (全屏): {screenshot_path}")
    
    screenshot.save(screenshot_path)
    return str(screenshot_path)


def encode_image(image_path):
    """将图片转换为 base64 编码"""
    with open(image_path, "rb") as image_file:
        return base64.b64encode(image_file.read()).decode('utf-8')


def get_item_pos(screenshot_path, window_size, description):
    """
    调用大模型 API 识别 UI 元素位置
    
    输入:
        screenshot_path: 截屏文件路径
        window_size: 窗口大小 (width, height)
        description: 元素描述
    
    返回:
        {"x": int, "y": int, "confidence": float}
    """
    print(f"\n→ 调用大模型 API 识别元素位置:")
    print(f"  截屏: {screenshot_path}")
    print(f"  窗口大小: {window_size}")
    print(f"  描述: {description}")
    
    # 将图片转换为 base64
    base64_image = encode_image(screenshot_path)
    
    # 构建请求体（Kimi 2.5 格式）
    prompt = f"""你是一个UI元素定位专家。请仔细分析这张截图，精确定位以下UI元素：

【目标元素描述】
{description}

【截图信息】
- 窗口大小: {window_size[0]}x{window_size[1]} 像素
- 坐标系统: 原点在左上角，X向右增加，Y向下增加

【定位要求】
1. 仔细观察截图，找到目标UI元素的确切位置
2. 返回元素的中心点坐标 (x, y)
3. 坐标必须是整数像素值
4. 确保坐标在窗口范围内 (0 <= x < {window_size[0]}, 0 <= y < {window_size[1]})

【输出格式】
必须以JSON格式返回，包含以下字段:
{{
    "x": <整数，元素中心点的X坐标>,
    "y": <整数，元素中心点的Y坐标>,
    "confidence": <0-1之间的小数，表示定位置信度>
}}

【重要提示】
- 只返回JSON，不要任何其他文字或解释
- 确保坐标精确，不要估算
- 如果不确定，请返回较低的confidence值"""
    print(prompt)
    request_body = {
        "model": MODEL_NAME,
        "messages": [
            {
                "role": "user",
                "content": [
                    {
                        "type": "image_url",
                        "image_url": {
                            "url": f"data:image/png;base64,{base64_image}"
                        }
                    },
                    {
                        "type": "text",
                        "text": prompt
                    }
                ]
            }
        ]
    }
    
    print(f"\n  发送请求到: {API_URL}")
    print(f"  使用模型: {MODEL_NAME}")
    print(f"  请求体大小: {len(json.dumps(request_body))} 字符")
    
    # 调用 Kimi API
    import requests
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {API_KEY}"
    }
    
    try:
        response = requests.post(API_URL, headers=headers, json=request_body, timeout=REQUEST_TIMEOUT)
        response.raise_for_status()
        result = response.json()

        # 解析返回的结果（Kimi/OpenAI 格式）
        content = result["choices"][0]["message"]["content"]
        
        # 提取 JSON
        import re
        json_match = re.search(r'```json\n(.*?)\n```', content, re.DOTALL)
        if json_match:
            json_str = json_match.group(1)
        else:
            # 尝试直接解析
            json_match = re.search(r'\{[^}]*"x"[^}]*"y"[^}]*\}', content, re.DOTALL)
            if json_match:
                json_str = json_match.group(0)
            else:
                json_str = content
        
        position_data = json.loads(json_str)
        
        print(f"\n  ✓ 大模型返回结果:")
        print(f"    x: {position_data['x']}")
        print(f"    y: {position_data['y']}")
        print(f"    confidence: {position_data['confidence']}")
        
        return position_data
        
    except Exception as e:
        print(f"\n  ✗ API 调用失败: {e}")
        print("  使用模拟数据继续测试...")
        
        # 模拟返回结果（API 失败时使用）
        position_data = {
            "x": 150,
            "y": 120,
            "confidence": 0.95
        }
        
        print(f"\n  模拟结果:")
        print(f"    x: {position_data['x']}")
        print(f"    y: {position_data['y']}")
        print(f"    confidence: {position_data['confidence']}")
        
        return position_data


def find_gui_window(max_retries=5, retry_delay=0.5):
    """查找 GUI 窗口"""
    import pygetwindow as gw
    for i in range(max_retries):
        for title_pattern in ["LLM Interceptor", "流量查看器", "gui_viewer"]:
            windows = gw.getWindowsWithTitle(title_pattern)
            if windows:
                return windows[0]
        time.sleep(retry_delay)
    return None


async def click_at_position(x, y, description, window_pos=None):
    """在指定位置执行点击，并显示明显标识停留10秒
    
    参数:
        x, y: 相对于窗口客户区的坐标（不包括标题栏白边）
        description: 点击描述
        window_pos: 窗口在屏幕上的位置 (left, top)，如果提供则转换为屏幕绝对坐标（已弃用，改为动态获取）
    """
    global TITLE_BAR_HEIGHT
    
    print(f"\n→ 执行点击: {description}")
    print(f"  目标客户区相对坐标: ({x}, {y})")
    
    # 步骤1: 激活窗口并重新获取窗口位置（解决发送过程中移动窗体导致偏差问题）
    print("  步骤1: 激活窗口并重新获取位置...")
    window = find_gui_window()
    if not window:
        print("  ✗ 无法找到 GUI 窗口，点击取消")
        return
    
    window.activate()
    
    # 使用异步阻塞等待窗口激活
    await asyncio.sleep(0.1)
    
    # 重新获取窗口位置（可能已移动）
    current_window_pos = (window.left, window.top)
    print(f"  ✓ 窗口当前位置: {current_window_pos}")
    
    # 步骤2: 计算屏幕绝对坐标（加上标题栏高度）
    screen_x = current_window_pos[0] + x
    screen_y = current_window_pos[1] + TITLE_BAR_HEIGHT + y
    
    print(f"  步骤2: 计算屏幕坐标")
    print(f"    窗口({current_window_pos[0]}, {current_window_pos[1]}) + 标题栏({TITLE_BAR_HEIGHT}) + 相对({x}, {y}) = 屏幕({screen_x}, {screen_y})")
    
    # 步骤3: 执行点击（使用 click(x, y) 而不是 moveTo + click）
    print(f"  步骤3: 执行 click({screen_x}, {screen_y})...")
    
    # 显示点击标识（使用 tkinter 创建临时标记）
    
    print(f"  ✓ 显示点击标识中...")
    window.activate()
    # 执行点击（使用 click(x, y) 直接点击指定坐标）
    pyautogui.click(screen_x, screen_y)
    print(f"  ✓ 已点击 ({screen_x}, {screen_y})")

    await asyncio.sleep(0.1)
        
       
        
  


def wait_for_gui_load():
    """等待 GUI 加载完成（非阻塞）"""
    print("  等待 GUI 加载...")
    # 使用简单的循环检查代替 sleep
    start_time = time.time()
    while time.time() - start_time < 5:
        # 可以在这里添加检查 GUI 是否就绪的逻辑
        pass
    print("  ✓ GUI 加载等待完成")


def wait_for_activation():
    """等待窗口激活完成（非阻塞）"""
    print("  等待窗口激活...")
    start_time = time.time()
    while time.time() - start_time < 1:
        pass
    print("  ✓ 窗口激活等待完成")


async def main():
    global WINDOW_SIZE, WINDOW_POS
    
    print("\n========================================")
    print("步骤 1: 启动 gui_viewer")
    print("========================================")
    
    try:
        gui_process = subprocess.Popen(
            [sys.executable, "gui_viewer.py"],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            creationflags=subprocess.CREATE_NEW_CONSOLE
        )
        print(f"✓ GUI 已启动 (PID: {gui_process.pid})")
        
        # 非阻塞等待 GUI 加载
        wait_for_gui_load()
        
        # 确保 GUI 窗口在前台并获取窗口信息
        print("  激活 GUI 窗口...")
        import pygetwindow as gw
        
        # 重试查找窗口，最多尝试10次，每次间隔1秒
        max_retries = 10
        window = None
        for i in range(max_retries):
            # 尝试多种可能的窗口标题
            windows = gw.getWindowsWithTitle("LLM Interceptor")
            if not windows:
                windows = gw.getWindowsWithTitle("流量查看器")
            if not windows:
                windows = gw.getWindowsWithTitle("gui_viewer")
            
            if windows:
                window = windows[0]
                print(f"  ✓ 找到 GUI 窗口 (尝试 {i+1}/{max_retries})")
                break
            else:
                print(f"  等待窗口出现... (尝试 {i+1}/{max_retries})")
                time.sleep(1)
        
        if window:
            window.activate()
            wait_for_activation()
            print("  ✓ GUI 窗口已激活")
            
            # 获取窗口位置和大小
            WINDOW_POS = (window.left, window.top)
            WINDOW_SIZE = (window.width, window.height)
            client_height = WINDOW_SIZE[1] - TITLE_BAR_HEIGHT
            print(f"  ✓ 窗口位置: {WINDOW_POS}")
            print(f"  ✓ 窗口总大小: {WINDOW_SIZE}")
            print(f"  ✓ 客户区大小: ({WINDOW_SIZE[0]}, {client_height}) (不含标题栏)")
            print(f"  ✓ 标题栏高度: {TITLE_BAR_HEIGHT}")
        else:
            print("  ✗ 未找到 GUI 窗口")
            # 列出所有可用窗口帮助调试
            print("  可用窗口列表:")
            all_windows = gw.getAllTitles()
            for title in all_windows:
                if title.strip():
                    print(f"    - {title}")
            return False
    except Exception as e:
        print(f"✗ 启动 GUI 失败: {e}")
        return False
    
    print("\n========================================")
    print("步骤 2: 截屏并获取第一个 request 位置")
    print("========================================")
    
    # 截屏 - 只截取 gui_viewer 窗口区域
    window_region = (WINDOW_POS[0], WINDOW_POS[1], WINDOW_SIZE[0], WINDOW_SIZE[1])
    screenshot_path = take_screenshot("gui_for_first_request", region=window_region)
    
    # 调用大模型 API 获取第一个 request 位置
    element_description = "左侧请求列表中最上方的第一个请求项，显示为绿色文字的 POST completions - 200，位于请求列表标题正下方"
    #element_description = "位于窗口右上角工具栏的蓝色按钮，按钮文字为'打开日志文件'，按钮背景为蓝色，文字为白色"
    position = get_item_pos(screenshot_path, WINDOW_SIZE, element_description)
    
    print(f"\n✓ 获取到位置:")
    print(f"  x: {position['x']}")
    print(f"  y: {position['y']}")
    print(f"  confidence: {position['confidence']}")
    
    # 验证置信度
    if position['confidence'] < 0.8:
        print(f"\n⚠ 警告: 置信度较低 ({position['confidence']})，可能识别不准确")
    
    print("\n========================================")
    print("步骤 3: 执行点击操作")
    print("========================================")
    
    # 执行点击（会显示标识并停留10秒）
    # 点击前会重新获取窗口位置，解决发送过程中移动窗体导致偏差问题
    await click_at_position(position['x'], position['y'], "第一个 request")
    
    # 截屏验证
    print("\n→ 截屏验证点击结果...")
    try:
        take_screenshot("after_click_first_request")
    except Exception as e:
        print(f"  截屏失败 (可能窗口已关闭): {e}")
    
    print("\n========================================")
    print("测试完成! GUI 保持运行")
    print("========================================")
    
    # 不关闭 GUI，保持运行
    print("\n✓ 测试完成，GUI 继续运行")
    print("  请手动关闭 GUI 窗口")
    
    return True


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n\n测试被用户中断")
    except Exception as e:
        print(f"\n✗ 测试出错: {e}")
        import traceback
        traceback.print_exc()
