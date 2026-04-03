# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## 项目概述

LLM Interceptor 是一个用于监控和可视化 LLM Agent 与大模型 API 通信流量的工具。它使用 mitmproxy 作为 HTTP/HTTPS 代理拦截流量，并提供 PyQt5 GUI 实时显示捕获的请求和响应。

## 核心架构

### 三层架构

1. **拦截层** (`interception_script.py`)
   - 基于 mitmproxy 的 addon 机制
   - `LLMInterceptor` 类实现 `request()` 和 `response()` 钩子
   - 域名白名单过滤 (`TARGET_HOSTS`)
   - 流式响应处理（SSE 格式解析）
   - 敏感信息掩码（Authorization、API Key 等）
   - 输出 JSONL 格式日志到 `gui_log/` 目录

2. **GUI 层** (`gui_viewer.py`)
   - PyQt5 主窗口 (`LLMInterceptorGUI`)
   - 左侧：请求列表 (`QListWidget`)
   - 右侧：详情面板（Request/Response 标签页）
   - 底部：Python 控制台 (`ConsoleWidget`)
   - 文件监控：`QFileSystemWatcher` 实现增量更新
   - 状态保持：选中项和滚动位置在刷新时保持

3. **测试层** (多个 `test_*.py` 文件)
   - `test_gui.py`: 生成模拟日志数据
   - `test_e2e*.py`: 端到端自动化测试
   - `test_click*.py`: GUI 交互测试

### 关键数据流

```
LLM Agent → HTTP Proxy (8082) → mitmproxy → interception_script.py
                                                    ↓
                                            JSONL 日志文件
                                                    ↓
                                            QFileSystemWatcher
                                                    ↓
                                            GUI 增量更新
```

## 常用命令

### 启动系统

```bash
# 完整启动（推荐）
start_all.bat

# 仅启动拦截器
start_interceptor.bat
# 或手动
mitmdump -s interception_script.py -p 8082 --set ssl_insecure=true

# 仅启动 GUI
start_gui.bat
# 或手动
python gui_viewer.py
```

### 测试

```bash
# 生成测试日志
python test_gui.py

# 端到端测试
python test_e2e.py
python test_e2e_automated.py

# GUI 交互测试
python test_click_first_request.py
```

### 配置代理

```bash
# Windows PowerShell
$env:HTTP_PROXY="http://127.0.0.1:8082"
$env:HTTPS_PROXY="http://127.0.0.1:8082"

# Windows CMD
set HTTP_PROXY=http://127.0.0.1:8082
set HTTPS_PROXY=http://127.0.0.1:8082

# Linux/macOS
export HTTP_PROXY="http://127.0.0.1:8082"
export HTTPS_PROXY="http://127.0.0.1:8082"
```

## 重要实现细节

### 拦截器 (interception_script.py)

- **域名过滤**: 只拦截 `TARGET_HOSTS` 中的域名，避免捕获无关流量
- **流式响应**: `extract_stream_content()` 处理 SSE 格式，`parse_sse_stream()` 提取 thinking 和 text 内容
- **敏感信息**: `sanitize_headers()` 对 Authorization 等 header 进行掩码（显示前 10 个字符）
- **日志格式**: 每行一个 JSON 对象，包含 index、timestamp、url、method、status_code、headers、body 等字段
- **条件导入**: 使用 `IN_MITMPROXY` 标志避免在非 mitmproxy 环境中导入 mitmproxy 模块
- **固定日志文件**: 使用固定文件名 `llm_traffic_latest.jsonl`，每次启动时清空（"w" 模式），避免 GUI 读取错误文件

### GUI 查看器 (gui_viewer.py)

- **增量更新**: `load_log_file()` 使用 `self.last_loaded_count` 跟踪已加载的日志条数，只添加新条目
- **固定文件优先**: `load_latest_log()` 优先加载 `llm_traffic_latest.jsonl`，如果不存在则查找其他日志文件
- **状态保持**: 
  - 刷新前保存选中项的 index (`self.selected_index`)
  - 刷新前保存滚动位置 (`self.detail_scroll_position`)
  - 刷新后恢复状态
- **文件监控**: `QFileSystemWatcher` 监听日志文件变化，自动触发增量更新
- **Python 控制台**: `ConsoleWidget` 提供持久执行环境，可访问 `viewer` 对象和主要模块
- **搜索功能**: 支持高亮显示搜索结果，使用 `QTextCharFormat` 设置背景色

### 日志格式 (JSONL)

日志文件固定为 `gui_log/llm_traffic_latest.jsonl`，每次启动拦截器会自动清空该文件。

每行是一个 JSON 对象：

```json
{
  "index": 1,
  "timestamp": "2026-03-17T14:50:10.302984",
  "request_time": "2026-03-17T14:50:03.747873",
  "url": "https://api.deepseek.com/anthropic/v1/messages",
  "method": "POST",
  "status_code": 200,
  "is_streaming": false,
  "request_headers": {...},
  "request_body": {...},
  "response_headers": {...},
  "response_body": {...}
}
```

## 配置修改

### 添加新的目标域名

编辑 `interception_script.py` 中的 `TARGET_HOSTS` 列表：

```python
TARGET_HOSTS = [
    "api.openai.com",
    "api.deepseek.com",
    # 添加新域名
    "api.example.com",
]
```

### 修改日志目录

编辑 `interception_script.py`：

```python
LOG_DIR = Path("gui_log")  # 修改为其他目录
```

### 修改监听端口

编辑批处理文件或手动启动时指定：

```bash
mitmdump -s interception_script.py -p 9000  # 使用 9000 端口
```

## 注意事项

- **CA 证书**: 首次运行需要信任 `~/.mitmproxy/mitmproxy-ca-cert.pem`，否则 HTTPS 请求会失败
- **端口占用**: 默认使用 8082 端口，确保端口未被占用
- **日志文件**: 每次启动拦截器会创建新的日志文件，文件名包含时间戳
- **性能**: 代理会增加网络延迟，仅用于调试和开发
- **安全**: 日志可能包含敏感信息（API Key、对话内容），妥善保管
- **编码**: 批处理文件使用 UTF-8 编码（`chcp 65001`）
