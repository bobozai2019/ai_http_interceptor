#!/usr/bin/env python3
"""
简单测试脚本，只测试核心功能
"""

import json
import os
from pathlib import Path

# 直接复制需要测试的函数

def sanitize_headers(headers):
    """对敏感 header 进行掩码处理"""
    SENSITIVE_HEADERS = [
        "authorization",
        "x-api-key",
        "api-key",
    ]
    result = {}
    for key, value in headers.items():
        if key.lower() in SENSITIVE_HEADERS:
            # 只显示前10个字符
            if len(value) > 10:
                result[key] = value[:10] + "***"
            else:
                result[key] = "***"
        else:
            result[key] = value
    return result

def parse_json_safe(text):
    """安全解析 JSON，失败返回原始文本"""
    if not text:
        return None
    try:
        return json.loads(text)
    except (json.JSONDecodeError, TypeError):
        return text

def parse_sse_stream(content):
    """解析 SSE (Server-Sent Events) 流式响应"""
    result = {
        "type": "streaming",
        "thinking_content": "",
        "text_content": ""
    }
    
    lines = content.split('\n')
    current_event = None
    
    for line in lines:
        line = line.strip()
        if not line:
            if current_event:
                current_event = None
            continue
        
        if line.startswith('event:'):
            current_event = {"event": line[6:].strip()}
        elif line.startswith('data:') and current_event is not None:
            data_str = line[5:].strip()
            try:
                data = json.loads(data_str)
                
                # 提取 thinking 内容
                if data.get("type") == "content_block_delta":
                    delta = data.get("delta", {})
                    if delta.get("type") == "thinking_delta":
                        result["thinking_content"] += delta.get("thinking", "")
                    elif delta.get("type") == "text_delta":
                        result["text_content"] += delta.get("text", "")
            except json.JSONDecodeError:
                pass
    
    return result

def ensure_dir(path):
    """确保目录存在"""
    path.mkdir(parents=True, exist_ok=True)

# 测试用例
print("========================================")
print("LLM Interceptor 简单测试")
print("========================================")

# 测试 1: sanitize_headers
test_headers = {
    "Authorization": "Bearer sk-1234567890abcdef",
    "Content-Type": "application/json",
    "X-API-Key": "key-1234567890"
}
sanitized = sanitize_headers(test_headers)
print("\n测试 1: 敏感头掩码处理")
print(f"原始: {test_headers}")
print(f"处理后: {sanitized}")

# 测试 2: parse_json_safe
test_json = '{"key": "value"}'
test_invalid = "not json"
parsed_valid = parse_json_safe(test_json)
parsed_invalid = parse_json_safe(test_invalid)
print("\n测试 2: JSON 解析")
print(f"有效 JSON: {parsed_valid}")
print(f"无效 JSON: {parsed_invalid}")

# 测试 3: SSE 解析
test_sse = """event: content_block_start
data: {"type":"content_block_start","index":0,"content_block":{"type":"text","text":""}}

event: content_block_delta
data: {"type":"content_block_delta","index":0,"delta":{"type":"thinking_delta","thinking":"用户"}}

event: content_block_delta
data: {"type":"content_block_delta","index":0,"delta":{"type":"thinking_delta","thinking":"说"}}

event: content_block_delta
data: {"type":"content_block_delta","index":0,"delta":{"type":"text_delta","text":"你好！"}}

event: content_block_stop
data: {"type":"content_block_stop","index":0}
"""
parsed_sse = parse_sse_stream(test_sse)
print("\n测试 3: SSE 流式解析")
print(f"Thinking: '{parsed_sse['thinking_content']}'")
print(f"Text: '{parsed_sse['text_content']}'")

# 测试 4: 日志目录
LOG_DIR = Path("logs")
ensure_dir(LOG_DIR)
print("\n测试 4: 日志目录")
print(f"目录存在: {LOG_DIR.exists()}")
print(f"目录路径: {LOG_DIR.absolute()}")

# 测试 5: 时间戳格式
import datetime
log_file = LOG_DIR / f"llm_traffic_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.jsonl"
print("\n测试 5: 日志文件格式")
print(f"文件名: {log_file.name}")

# 测试 6: Extensions 解析
test_request_body = json.dumps({
    "model": "DeepSeek-V3.2",
    "messages": [
        {"role": "user", "content": "你好"}
    ],
    "extensions": {
        "tool_calls": [
            {"name": "list_files", "parameters": {"directory": "D:\\tool\\AI\\ccswitch"}}
        ],
        "temperature": 0.7
    }
})
parsed_body = parse_json_safe(test_request_body)
print("\n测试 6: Extensions 解析")
if "extensions" in parsed_body:
    print(f"Extensions 存在: {list(parsed_body['extensions'].keys())}")
else:
    print("Extensions 不存在")

print("\n========================================")
print("测试完成！")
print("========================================")
