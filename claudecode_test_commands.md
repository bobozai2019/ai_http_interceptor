# ClaudeCode Extensions 测试指令

## 测试目的
验证ClaudeCode在DeepSeek后端下是否发送extensions字段

## 测试前准备
1. 确保拦截器正在运行（端口8080）
2. 确保ClaudeCode配置使用DeepSeek后端
3. 准备查看日志文件：`logs/llm_traffic_*.jsonl`

---

## 测试场景1：文件系统操作

### 指令1：列出当前目录文件
```
请列出当前目录的所有文件和文件夹
```

**预期结果：** ClaudeCode会调用list_files工具，发送包含extensions的请求

### 指令2：读取文件内容
```
请读取README.md文件的内容
```

**预期结果：** ClaudeCode会调用read_file工具，发送包含extensions的请求

### 指令3：搜索文件
```
请在当前目录下搜索所有.py文件
```

**预期结果：** ClaudeCode会调用search_files工具，发送包含extensions的请求

---

## 测试场景2：代码执行

### 指令4：运行Python代码
```
请运行这段Python代码并显示结果：
import os
print(f"当前目录: {os.getcwd()}")
print(f"Python版本: {os.sys.version}")
```

**预期结果：** ClaudeCode会调用execute_code工具，发送包含extensions的请求

### 指令5：运行测试
```
请运行test_simple.py测试文件
```

**预期结果：** ClaudeCode会调用run_tests工具，发送包含extensions的请求

---

## 测试场景3：Git操作

### 指令6：查看Git状态
```
请查看当前Git仓库的状态
```

**预期结果：** ClaudeCode会调用git_status工具，发送包含extensions的请求

### 指令7：查看Git日志
```
请显示最近5条Git提交记录
```

**预期结果：** ClaudeCode会调用git_log工具，发送包含extensions的请求

### 指令8：查看Git差异
```
请查看当前工作区的修改内容
```

**预期结果：** ClaudeCode会调用git_diff工具，发送包含extensions的请求

---

## 测试场景4：多工具链调用

### 指令9：项目分析
```
请分析这个项目的结构，包括：
1. 列出所有文件
2. 读取package.json或requirements.txt
3. 查看最近的Git提交
4. 总结项目功能
```

**预期结果：** ClaudeCode会依次调用多个工具，每个请求都包含extensions

### 指令10：代码审查
```
请对interception_script.py进行代码审查：
1. 读取文件内容
2. 检查代码质量
3. 运行相关测试
4. 提供改进建议
```

**预期结果：** ClaudeCode会调用read_file、run_tests等多个工具，发送包含extensions的请求

---

## 测试场景5：MCP工具调用

### 指令11：使用MCP工具
```
请使用MCP工具获取当前时间
```

**预期结果：** 如果配置了MCP服务器，ClaudeCode会调用MCP工具，发送包含extensions的请求

### 指令12：数据库操作（如果有配置）
```
请查询数据库中的用户表
```

**预期结果：** 如果配置了数据库MCP服务器，ClaudeCode会调用数据库工具，发送包含extensions的请求

---

## 验证步骤

### 1. 执行测试指令
在ClaudeCode中依次输入上述指令，等待每个指令完成

### 2. 查看日志文件
```bash
# 查看最新的日志文件
Get-ChildItem logs\llm_traffic_*.jsonl | Sort-Object LastWriteTime -Descending | Select-Object -First 1

# 搜索extensions字段
Get-Content logs\llm_traffic_*.jsonl | Select-String "extensions"

# 查看特定工具调用
Get-Content logs\llm_traffic_*.jsonl | Select-String "list_files|read_file|execute_code|git_status"
```

### 3. 分析日志内容
检查日志中是否包含：
- `extensions.tool_calls` - 工具调用信息
- `extensions.mcp_context` - MCP上下文信息
- 工具名称和参数

---

## 预期的日志格式

```json
{
  "index": 1,
  "timestamp": "2026-03-16T10:00:00.000000",
  "request_time": "2026-03-16T10:00:00.000000",
  "url": "https://api.deepseek.com/anthropic/v1/messages",
  "method": "POST",
  "status_code": 200,
  "is_streaming": true,
  "request_headers": {...},
  "request_body": {
    "model": "DeepSeek-V3.2",
    "messages": [...],
    "extensions": {
      "tool_calls": [
        {
          "name": "list_files",
          "parameters": {
            "directory": ".",
            "recursive": false
          }
        }
      ],
      "mcp_context": {
        "server": "filesystem",
        "version": "1.0"
      }
    }
  },
  "response_headers": {...},
  "response_body": {...}
}
```

---

## 快速测试脚本

如果想要快速测试，可以按顺序执行以下指令：

```
1. 请列出当前目录的文件
2. 请读取interception_script.py文件
3. 请运行：print('Hello World')
4. 请查看Git状态
```

这4个指令会触发4种不同的工具调用，覆盖主要的extensions使用场景。

---

## 注意事项

1. **确保MCP服务器配置正确** - 如果ClaudeCode没有配置MCP服务器，某些工具调用可能不会触发extensions
2. **查看拦截器控制台输出** - 拦截器会在控制台显示extensions信息
3. **对比不同场景** - 不同工具调用可能产生不同的extensions结构
4. **检查时间戳** - 确保查看的是最新的日志文件

---

## 故障排查

### 如果没有看到extensions字段：
1. 检查ClaudeCode是否真的调用了工具（查看ClaudeCode的输出）
2. 确认拦截器正在运行并捕获流量
3. 检查DeepSeek API配置是否正确
4. 查看拦截器日志是否有错误信息

### 如果extensions结构不完整：
1. 检查MCP服务器配置
2. 确认工具调用是否成功
3. 查看DeepSeek API响应内容

---

## 测试完成检查清单

- [ ] 文件系统操作触发extensions
- [ ] 代码执行触发extensions  
- [ ] Git操作触发extensions
- [ ] 多工具链调用触发extensions
- [ ] 日志中包含完整的extensions字段
- [ ] extensions.tool_calls包含正确的工具名称和参数
- [ ] extensions.mcp_context包含正确的服务器信息

完成所有测试后，您应该能够确认ClaudeCode在DeepSeek后端下是否正确发送extensions字段。