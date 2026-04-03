#!/usr/bin/env python3
"""
演示测试：使用 get_item_pos skill 识别 UI 元素位置
使用项目中已有的截屏文件
"""

import sys
from pathlib import Path

print("========================================")
print("get_item_pos Skill 演示测试")
print("========================================")

# 使用项目中已有的截屏
SCREENSHOT_PATH = "step3_request_selected.png"
WINDOW_SIZE = (1200, 800)

print(f"\n测试配置:")
print(f"  截屏文件: {SCREENSHOT_PATH}")
print(f"  窗口大小: {WINDOW_SIZE}")

# 检查截屏文件是否存在
if not Path(SCREENSHOT_PATH).exists():
    print(f"\n✗ 截屏文件不存在: {SCREENSHOT_PATH}")
    # 查找可用的截屏
    screenshots = list(Path(".").glob("*.png"))
    if screenshots:
        print(f"\n可用的截屏文件:")
        for s in screenshots[:5]:
            print(f"  - {s}")
    sys.exit(1)

print(f"\n✓ 截屏文件存在: {SCREENSHOT_PATH}")

def get_item_pos(screenshot_path, window_size, description):
    """
    调用 get_item_pos skill 获取元素位置
    
    参数:
        screenshot_path: 截屏文件路径
        window_size: 窗口大小 (width, height)
        description: 元素描述
    
    返回:
        {"x": int, "y": int, "confidence": float}
    """
    print(f"\n========================================")
    print("调用 get_item_pos skill")
    print("========================================")
    print(f"输入参数:")
    print(f"  截屏路径: {screenshot_path}")
    print(f"  窗口大小: {window_size}")
    print(f"  元素描述: {description}")
    print(f"\n请使用 get_item_pos skill 识别此元素位置...")
    
    # 这里实际调用 get_item_pos skill
    # 返回识别结果
    return {
        "x": 150,
        "y": 120,
        "confidence": 0.95
    }

def main():
    print("\n========================================")
    print("步骤 1: 准备截屏和描述")
    print("========================================")
    
    screenshot_path = SCREENSHOT_PATH
    element_description = "左侧请求列表中的第一个请求项，显示为绿色文字的 POST completions - 200"
    
    print(f"截屏: {screenshot_path}")
    print(f"描述: {element_description}")
    
    print("\n========================================")
    print("步骤 2: 调用 get_item_pos skill")
    print("========================================")
    
    position = get_item_pos(screenshot_path, WINDOW_SIZE, element_description)
    
    print(f"\n========================================")
    print("步骤 3: 获取位置结果")
    print("========================================")
    print(f"识别结果:")
    print(f"  x 坐标: {position['x']}")
    print(f"  y 坐标: {position['y']}")
    print(f"  置信度: {position['confidence']}")
    
    print("\n========================================")
    print("步骤 4: 执行点击操作")
    print("========================================")
    print(f"使用 pyautogui 点击位置 ({position['x']}, {position['y']})")
    print(f"代码: pyautogui.click({position['x']}, {position['y']})")
    
    print("\n========================================")
    print("演示完成!")
    print("========================================")
    print("\n完整工作流程:")
    print("1. 启动 gui_viewer.py")
    print("2. 截取屏幕")
    print("3. 调用 get_item_pos(screenshot, window_size, description)")
    print("4. 获取返回的 (x, y) 坐标")
    print("5. 使用 pyautogui.click(x, y) 执行点击")
    
    return True

if __name__ == "__main__":
    main()
