# LLM Interceptor - 流量拦截与GUI查看器

> 精确监控和可视化 LLM Agent 与大模型 API 的通信流量

## 功能特性

### 核心功能
- ✅ 精确捕获请求 Headers 和 Body
- ✅ 精确捕获响应 Content
- ✅ 支持流式响应处理
- ✅ 支持多种大模型 API（DeepSeek、Anthropic、OpenAI、Google Gemini 等）
- ✅ 输出格式化的 JSONL 日志

### GUI 查看器特性
- ✅ 实时显示拦截的流量
- ✅ 自动刷新日志数据
- ✅ 选中状态保持（刷新不取消选中）
- ✅ 详情面板滚动位置保持
- ✅ 增量更新（只添加新数据，不重建列表）
- ✅ 清晰的请求/响应详情展示
- ✅ 状态码颜色标识（200绿色，400+红色，其他橙色）

### 便捷启动脚本
- ✅ `start_all.bat` - 一键启动拦截器+GUI+测试
- ✅ `start_interceptor.bat` - 仅启动拦截器
- ✅ `start_gui.bat` - 仅启动GUI查看器
- ✅ `start_all_simple.bat` - 简化版完整启动

## 快速开始

### 1. 安装依赖

```bash
cd llm-interceptor
pip install -r requirements.txt
```

**依赖包：**
- `mitmproxy>=8.0.0` - HTTP/HTTPS 代理
- `PyQt5>=5.15.0` - GUI 框架
- `requests>=2.25.0` - HTTP 请求库
- `urllib3>=1.26.0` - URL 处理库

### 2. 启动方式

#### 方式一：一键启动（推荐）

```bash
# Windows
start_all.bat

# 或使用简化版
start_all_simple.bat
```

这将自动：
1. 启动拦截器（端口 8082）
2. 启动 GUI 查看器
3. 运行测试脚本生成示例日志

#### 方式二：分别启动

```bash
# 终端1：启动拦截器
start_interceptor.bat
# 或
mitmdump -s interception_script.py -p 8082 --set ssl_insecure=true

# 终端2：启动GUI
start_gui.bat
# 或
python gui_viewer.py
```

#### 方式三：手动启动

```bash
# 启动拦截器
mitmdump -s interception_script.py -p 8082 --set ssl_insecure=true

# 启动GUI查看器
python gui_viewer.py
```

### 3. 配置代理

在你的 Agent 启动前设置环境变量：

```bash
# Linux/macOS
export HTTP_PROXY="http://127.0.0.1:8082"
export HTTPS_PROXY="http://127.0.0.1:8082"

# Windows (PowerShell)
$env:HTTP_PROXY="http://127.0.0.1:8082"
$env:HTTPS_PROXY="http://127.0.0.1:8082"

# Windows (CMD)
set HTTP_PROXY=http://127.0.0.1:8082
set HTTPS_PROXY=http://127.0.0.1:8082
```

### 4. 信任 CA 证书（关键步骤）

首次运行 mitmproxy 会自动生成 CA 证书，你需要将其添加到系统信任列表中：

**macOS：**
```bash
# 打开证书目录
open ~/.mitmproxy/

# 双击 mitmproxy-ca-cert.pem
# 在钥匙串访问中右键点击证书 -> 显示简介 -> 信任 -> 始终信任
```

**Linux：**
```bash
# 复制证书到系统目录
sudo cp ~/.mitmproxy/mitmproxy-ca-cert.pem /usr/local/share/ca-certificates/mitmproxy.crt
sudo update-ca-certificates
```

**Windows：**
```powershell
# 使用管理员权限
certutil -addstore Root ~/.mitmproxy/mitmproxy-ca-cert.pem
```

## 使用示例

### 使用测试脚本

```bash
# 运行测试脚本生成日志
python test_gui.py
```

测试脚本会生成 4 个测试请求到日志文件，GUI 会自动刷新显示。

### 启动 LLM Agent

```bash
# 设置代理环境变量
export HTTP_PROXY="http://127.0.0.1:8082"
export HTTPS_PROXY="http://127.0.0.1:8082"

# 启动你的 Agent（如 ClaudeCode、OpenCode 等）
your-agent-command "你好，请介绍一下你自己"
```

### 查看 GUI 界面

GUI 界面包含：
- **左侧面板**：请求列表，显示时间、方法、URL、状态码
- **右侧面板**：详细信息，分为 Request 和 Response 两个标签页
- **顶部工具栏**：打开日志文件、刷新按钮

**操作说明：**
- 点击左侧列表项查看详细信息
- 自动刷新：每 5 秒自动检查日志文件变化
- 手动刷新：点击刷新按钮立即更新
- 打开其他日志：点击"打开日志文件"按钮

## 日志格式

### 日志位置

日志文件保存在 `gui_log/` 目录，文件名格式：`llm_traffic_YYYYMMDD_HHMMSS.jsonl`

### 日志格式

每行是一个 JSON 对象，包含以下字段：

```json
{
  "index": 1,
  "timestamp": "2026-03-17T14:50:10.302984",
  "request_time": "2026-03-17T14:50:03.747873",
  "url": "https://api.deepseek.com/anthropic/v1/messages",
  "method": "POST",
  "status_code": 200,
  "is_streaming": false,
  "request_headers": {
    "Host": "api.deepseek.com",
    "User-Agent": "claude-cli/2.1.76 (external, cli)",
    "Authorization": "Bearer sk-***",
    "Content-Type": "application/json"
  },
  "request_body": {
    "model": "DeepSeek-V3.2",
    "max_tokens": 1024,
    "messages": [{"role": "user", "content": "..."}]
  },
  "response_headers": {
    "content-type": "application/json",
    "date": "Tue, 17 Mar 2026 06:50:03 GMT"
  },
  "response_body": {
    "id": "...",
    "type": "message",
    "role": "assistant",
    "content": [...]
  }
}
```

## 配置说明

### 修改目标域名

编辑 `interception_script.py` 中的 `TARGET_HOSTS` 列表：

```python
TARGET_HOSTS = [
    "api.anthropic.com",      # Anthropic (Claude)
    "api.openai.com",         # OpenAI (GPT)
    "api.deepseek.com",        # DeepSeek
    "deepseek.com",           # DeepSeek
    "generativelanguage.googleapis.com",  # Google Gemini
    "api.cohere.ai",         # Cohere
    "api.mistral.ai",        # Mistral
    "api.perplexity.ai",      # Perplexity
    "claude.ai",             # Claude AI
    "chatgpt.com",           # ChatGPT
]
```

### 修改日志目录

编辑 `interception_script.py`：

```python
# 日志目录
LOG_DIR = Path("gui_log")
```

### 修改监听端口

编辑批处理文件或手动启动时指定端口：

```bash
# 默认端口 8082
mitmdump -s interception_script.py -p 8082

# 使用其他端口
mitmdump -s interception_script.py -p 9000
```

### 敏感信息掩码

默认会对以下 Header 进行掩码处理：

```python
SENSITIVE_HEADERS = [
    "authorization",
    "x-api-key",
    "api-key",
]
```

## 常见问题

### Q: GUI 看不到新数据？

1. 检查拦截器是否正在运行
2. 检查代理是否正确设置
3. 检查 CA 证书是否已信任
4. 检查目标域名是否在白名单中
5. 点击 GUI 的刷新按钮

### Q: 选中状态为什么会消失？

**已修复**：GUI 现在支持选中状态保持，刷新时不会取消选中。

### Q: 详情面板为什么会跳到顶部？

**已修复**：GUI 现在支持滚动位置保持，刷新时保持原来的滚动位置。

### Q: 证书错误怎么办？

确保 CA 证书已正确添加到系统信任列表。如果是 Node.js 程序，可能还需要：

```bash
export NODE_EXTRA_CA_CERTS=~/.mitmproxy/mitmproxy-ca-cert.pem
```

### Q: 如何只拦截特定请求？

可以在终端中使用 mitmproxy 的过滤功能：

```bash
mitmdump -s interception_script.py -p 8082 "~d anthropic.com"
```

### Q: 日志文件太大怎么办？

可以修改 `SAVE_FULL_RESPONSE = False` 来限制保存的响应长度：

```python
# 只保存前 1000 个字符
SAVE_FULL_RESPONSE = False
```

## 高级用法

### 使用 Web 界面

```bash
mitmweb -s interception_script.py -p 8082
```

然后访问 http://127.0.0.1:8081 查看 Web 界面。

### 导出为 cURL 命令

你可以通过日志中的信息重新构建请求：

```bash
curl -X POST 'https://api.deepseek.com/anthropic/v1/messages' \
  -H 'Authorization: Bearer sk-***' \
  -H 'Content-Type: application/json' \
  -d '{"model":"DeepSeek-V3.2","messages":[{"role":"user","content":"Hello"}]}'
```

### 结合 jq 分析

统计 API 调用次数：

```bash
cat gui_log/llm_traffic_*.jsonl | jq -r '.url' | cut -d'/' -f4 | sort | uniq -c
```

提取所有请求的 model：

```bash
cat gui_log/llm_traffic_*.jsonl | jq -r '.request_body' | jq -r '.model' | sort | uniq -c
```

## 停止拦截器

### 方式一：关闭窗口

直接关闭批处理窗口或按 `Ctrl+C`。

### 方式二：手动停止

```bash
# Windows
taskkill /F /IM mitmdump.exe

# Linux/macOS
ps aux | grep mitmdump
kill <PID>
```

## 项目结构

```
llm-interceptor/
├── interception_script.py      # 拦截脚本
├── gui_viewer.py             # GUI 查看器
├── test_gui.py              # 测试脚本
├── requirements.txt          # 依赖列表
├── start_all.bat            # 完整启动脚本
├── start_interceptor.bat    # 拦截器启动脚本
├── start_gui.bat            # GUI 启动脚本
├── start_all_simple.bat     # 简化版启动脚本
├── gui_log/                # 日志目录
│   └── llm_traffic_*.jsonl
└── gui_viewer.log           # GUI 日志
```

## 注意事项

1. **仅用于调试**：此工具仅适用于调试和开发目的，请勿用于生产环境
2. **安全风险**：CA 证书私钥存储在 `~/.mitmproxy/` 目录，请妥善保管
3. **性能影响**：代理会增加一定的网络延迟
4. **隐私考虑**：日志文件可能包含敏感信息，请妥善保管
5. **端口占用**：默认使用 8082 端口，如被占用请修改配置

## 技术栈

- **代理**：mitmproxy 8.0+
- **GUI**：PyQt5 5.15+
- **日志格式**：JSONL (每行一个 JSON 对象)
- **支持平台**：Windows, macOS, Linux

## 更新日志

### v2.0 (2026-03-17)
- ✨ 新增 GUI 查看器，支持实时显示流量
- ✨ 新增增量更新机制，避免列表重建
- ✨ 新增选中状态保持功能
- ✨ 新增滚动位置保持功能
- ✨ 新增多个便捷启动脚本
- ✨ 新增测试脚本自动生成日志
- 🐛 修复刷新时选中状态丢失问题
- 🐛 修复刷新时详情面板置顶问题
- 🐛 修复批处理文件编码问题

### v1.0
- ✅ 基础拦截功能
- ✅ 支持 JSONL 日志输出
- ✅ 支持多种 LLM API
