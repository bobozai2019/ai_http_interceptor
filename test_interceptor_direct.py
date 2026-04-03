#!/usr/bin/env python3
"""直接测试拦截器的写入功能"""

import json
from pathlib import Path
from datetime import datetime

# 模拟拦截器的写入逻辑
LOG_DIR = Path("gui_log")
LOG_FILE = LOG_DIR / "llm_traffic_latest.jsonl"

print(f"测试文件: {LOG_FILE.absolute()}")
print(f"文件存在: {LOG_FILE.exists()}")

# 清空文件（模拟拦截器启动）
with open(LOG_FILE, "w", encoding="utf-8") as f:
    pass

print(f"清空后文件大小: {LOG_FILE.stat().st_size}")

# 模拟写入一条日志
log_data = {
    "index": 1,
    "timestamp": datetime.now().isoformat(),
    "url": "https://api.openai.com/v1/chat/completions",
    "method": "POST",
    "status_code": 200,
    "request_body": {"model": "gpt-4", "messages": []},
    "response_body": {"choices": []}
}

with open(LOG_FILE, "a", encoding="utf-8") as f:
    f.write(json.dumps(log_data, ensure_ascii=False) + "\n")
    f.flush()

print(f"写入后文件大小: {LOG_FILE.stat().st_size}")
print(f"文件内容:")
with open(LOG_FILE, "r", encoding="utf-8") as f:
    print(f.read())
