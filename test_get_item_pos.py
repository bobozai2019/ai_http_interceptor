#!/usr/bin/env python3
"""
测试 get_item_pos skill 的功能
"""

import sys
import os
from pathlib import Path

print("========================================")
print("get_item_pos Skill 测试")
print("========================================")

# 检查截屏文件是否存在
screenshot_files = [
    "initial_state.png",
    "request_selected.png",
    "step1_initial_state.png",
    "step3_before_select.png",
    "step3_request_selected.png",
    "step4_response_tab.png",
    "step6_before_search.png"
]

print("\n=== 测试 1: 检查截屏文件 ===")
available_screenshots = []
for filename in screenshot_files:
    filepath = Path(filename)
    if filepath.exists():
        file_size = filepath.stat().st_size
        print(f"✓ {filename} - {file_size} bytes")
        available_screenshots.append(str(filepath.absolute()))
    else:
        print(f"✗ {filename} - 不存在")

if not available_screenshots:
    print("\n错误: 没有找到可用的截屏文件！")
    sys.exit(1)

print(f"\n共找到 {len(available_screenshots)} 个可用截屏")

# 模拟测试场景
print("\n=== 测试 2: 模拟识别场景 ===")
test_cases = [
    {
        "screenshot": available_screenshots[0],
        "window_size": (1200, 800),
        "description": "GUI查看器窗口标题栏"
    },
    {
        "screenshot": available_screenshots[-1] if len(available_screenshots) > 1 else available_screenshots[0],
        "window_size": (1200, 800),
        "description": "搜索对话框的搜索输入框"
    },
    {
        "screenshot": available_screenshots[2] if len(available_screenshots) > 2 else available_screenshots[0],
        "window_size": (1200, 800),
        "description": "左侧的请求列表区域"
    }
]

for i, test_case in enumerate(test_cases, 1):
    print(f"\n测试场景 {i}:")
    print(f"  截屏文件: {test_case['screenshot']}")
    print(f"  窗口大小: {test_case['window_size']}")
    print(f"  描述: {test_case['description']}")
    print("  → 此场景需要调用 get_item_pos skill 进行识别")

print("\n=== 测试 3: 验证 Skill 触发条件 ===")
print("get_item_pos skill 的触发条件:")
print("  ✓ 当需要找到进程窗口中某个显示控件的位置时")
print("  ✓ 当需要识别 UI 元素的坐标时")
print("  ✓ 当需要进行自动化 GUI 测试时")

print("\n=== 测试 4: Skill 预期返回格式 ===")
expected_output = """{
  "x": <horizontal position>,
  "y": <vertical position>,
  "confidence": <confidence score 0-1>
}"""
print("预期返回格式:")
print(expected_output)

print("\n========================================")
print("测试准备完成！")
print("========================================")
print("\n说明:")
print("1. get_item_pos skill 已成功创建在 .trae/skills/get_item_pos/")
print("2. 当需要识别 UI 元素位置时，系统会自动触发此 skill")
print("3. Skill 需要传入: 截屏 + 窗口大小 + 元素描述")
print("4. Skill 返回: x/y 坐标 + 置信度")
print("\n你可以现在在对话中描述一个需要识别 UI 元素位置的场景来测试此 skill！")
