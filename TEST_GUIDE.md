# 搜索高亮功能测试指南

## 概述

本文档介绍了如何测试 LLM Interceptor 的搜索高亮功能，结合 `get_item_pos` skill 和真实的 `gui_viewer.py` 界面。

## 测试文件说明

### 1. test_get_item_pos.py - Skill 测试准备
- 用途：检查截屏文件，模拟识别场景
- 运行：`python test_get_item_pos.py`

### 2. test_e2e_search.py - 端到端测试框架
- 用途：准备完整的测试流程，定义 UI 元素
- 运行：`python test_e2e_search.py`

### 3. test_e2e_automated.py - 自动化测试脚本
- 用途：完整的自动化测试框架，集成 pyautogui 和 get_item_pos
- 运行：`python test_e2e_automated.py`

## 测试流程

### 完整的端到端测试步骤

1. **启动 GUI 查看器**
   - 运行：`python gui_viewer.py`
   - 或者通过测试脚本自动启动

2. **打开测试日志文件**
   - 使用 get_item_pos 识别"打开日志文件"按钮
   - 模拟点击按钮
   - 选择 `gui_log/llm_traffic_test.jsonl`

3. **选择第一个请求**
   - 使用 get_item_pos 识别左侧第一个请求项
   - 模拟点击选择

4. **打开搜索对话框**
   - 方法 1：识别并点击"搜索"按钮
   - 方法 2：按 Ctrl+F 快捷键

5. **执行搜索**
   - 识别搜索输入框位置
   - 输入搜索词 "https"
   - 验证高亮效果（黑底白字）

6. **测试"下一个"按钮**
   - 识别"下一个"按钮位置
   - 模拟点击
   - 验证高亮移动到下一个匹配项

7. **验证结果**
   - 截取屏幕
   - 验证高亮效果是否符合预期

## get_item_pos Skill 使用方式

### 输入参数
- **screenshot**: 截屏文件路径
- **window_size**: 窗口尺寸 (width, height)
- **description**: UI 元素描述

### 输出格式
```json
{
  "x": <horizontal_position>,
  "y": <vertical_position>,
  "confidence": <confidence_score_0-1>
}
```

### UI 元素描述示例

1. **打开日志文件按钮**
   - 描述："右上角的蓝色'打开日志文件'按钮"

2. **第一个请求项**
   - 描述："左侧请求列表中的第一个请求项"

3. **搜索按钮**
   - 描述："右上角的'搜索 (Ctrl+F)'按钮"

4. **搜索输入框**
   - 描述："搜索对话框中的搜索输入框"

5. **下一个按钮**
   - 描述："搜索对话框中的'下一个'按钮"

## 预期结果

### 高亮效果
- **背景色**: 黑色 (#000000)
- **前景色**: 白色 (#FFFFFF)
- **字体**: 加粗

### 搜索行为
- 实时搜索：输入时立即高亮第一个匹配
- 下一个按钮：点击后高亮移到下一个匹配
- 循环搜索：到达末尾后从开头重新搜索

## 手动测试步骤

如果自动化测试不可用，可以按以下步骤手动测试：

1. 启动 GUI：`python gui_viewer.py`
2. 点击"打开日志文件"，选择测试日志
3. 在左侧选择一个请求
4. 按 Ctrl+F 打开搜索对话框
5. 输入 "https" 观察高亮效果
6. 点击"下一个"按钮观察高亮移动
7. 验证高亮为黑底白字

## 依赖项

- **pyautogui**: 用于模拟鼠标和键盘操作
  - 安装：`pip install pyautogui`
  
- **PyQt5**: GUI 框架（已在 requirements.txt 中）
- **get_item_pos skill**: 用于 UI 元素位置识别

## 文件位置

```
llm-interceptor/
├── .trae/
│   └── skills/
│       └── get_item_pos/          # get_item_pos skill
│           └── SKILL.md
├── gui_viewer.py                   # 真实的 GUI 查看器
├── gui_log/
│   └── llm_traffic_test.jsonl      # 测试日志文件
├── test_get_item_pos.py            # Skill 测试准备
├── test_e2e_search.py              # 端到端测试框架
├── test_e2e_automated.py           # 自动化测试脚本
└── TEST_GUIDE.md                    # 本文档
```

## 注意事项

1. **窗口大小**: 确保测试时窗口大小一致（推荐 1200x800）
2. **pyautogui**: 运行自动化测试时不要移动鼠标
3. **截屏验证**: 测试过程中的截屏保存在 test_screenshots/ 目录
4. **高亮验证**: 确保高亮效果为黑底白字，而不是灰色
