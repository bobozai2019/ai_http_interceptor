#!/usr/bin/env python3
"""
手动生成测试日志数据
"""

import json
from datetime import datetime
from pathlib import Path

# 日志目录
LOG_DIR = Path("gui_log")
LOG_DIR.mkdir(parents=True, exist_ok=True)

# 使用固定文件名
log_file = LOG_DIR / "llm_traffic_latest.jsonl"

# 生成测试数据
test_data = [
    {
        "index": 1,
        "timestamp": datetime.now().isoformat(),
        "request_time": datetime.now().isoformat(),
        "url": "https://api.deepseek.com/anthropic/v1/messages",
        "method": "POST",
        "status_code": 200,
        "is_streaming": False,
        "request_headers": {
            "Host": "api.deepseek.com",
            "Authorization": "Bearer sk-***",
            "Content-Type": "application/json"
        },
        "request_body": {
            "model": "DeepSeek-V3.2",
            "max_tokens": 1024,
            "messages": [
                {"role": "user", "content": "你好，请介绍一下你自己"}
            ]
        },
        "response_headers": {
            "content-type": "application/json"
        },
        "response_body": {
            "id": "msg_test_001",
            "type": "message",
            "role": "assistant",
            "content": [
                {"type": "text", "text": "你好！我是 DeepSeek AI 助手。"}
            ]
        }
    },
    {
        "index": 2,
        "timestamp": datetime.now().isoformat(),
        "request_time": datetime.now().isoformat(),
        "url": "https://api.openai.com/v1/chat/completions",
        "method": "POST",
        "status_code": 200,
        "is_streaming": True,
        "request_headers": {
            "Host": "api.openai.com",
            "Authorization": "Bearer sk-***",
            "Content-Type": "application/json"
        },
        "request_body": {
            "model": "gpt-4",
            "messages": [
                {"role": "user", "content": "测试流式响应"}
            ],
            "stream": True
        },
        "response_headers": {
            "content-type": "text/event-stream"
        },
        "response_body": {
            "type": "streaming",
            "thinking_content": "用户在测试流式响应",
            "text_content": "这是一个流式响应测试"
        }
    }
]

# 写入日志文件
print(f"写入日志到: {log_file}")
with open(log_file, "w", encoding="utf-8") as f:
    for item in test_data:
        f.write(json.dumps(item, ensure_ascii=False) + "\n")

print(f"成功写入 {len(test_data)} 条记录")
print("请检查 GUI 是否显示数据")
