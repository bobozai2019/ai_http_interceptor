#!/usr/bin/env python3
"""
测试 extensions 字段捕获
发送一个包含 extensions 的请求到 DeepSeek API
"""

import requests
import json
from datetime import datetime
import urllib3

# 禁用SSL警告
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# DeepSeek API 配置
API_KEY = "sk-c928b1a67f7a4c1fa49602d8716aef5b"  # 需要替换为实际的 API Key
API_URL = "https://api.deepseek.com/anthropic/v1/messages"

def test_extensions_field():
    """测试 extensions 字段"""
    print("=" * 60)
    print("测试 extensions 字段捕获")
    print("=" * 60)
    
    # 构造包含 extensions 的请求
    request_data = {
        "model": "DeepSeek-V3.2",
        "max_tokens": 1024,
        "messages": [
            {
                "role": "user",
                "content": [
                    {
                        "type": "text",
                        "text": "测试 extensions 字段"
                    }
                ]
            }
        ],
        "extensions": {
            "tool_calls": [
                {
                    "name": "list_files",
                    "parameters": {
                        "directory": "D:\\tool\\AI\\ccswitch"
                    }
                }
            ],
            "temperature": 0.7
        }
    }
    
    print(f"\n📤 发送请求到 {API_URL}")
    print(f"📄 请求体:")
    print(json.dumps(request_data, indent=2, ensure_ascii=False))
    
    try:
        response = requests.post(
            API_URL,
            headers={
                "Authorization": f"Bearer {API_KEY}",
                "Content-Type": "application/json",
                "anthropic-beta": "claude-code-20250219,interleaved-thinking-2025-05-14,prompt-caching-scope-2026-01-05,effort-2025-11-24"
            },
            json=request_data,
            proxies={
                "http": "http://127.0.0.1:8082",
                "https": "http://127.0.0.1:8082"
            },
            timeout=60,
            verify=False
        )
        
        print(f"\n📥 响应状态: {response.status_code}")
        
        if response.status_code == 200:
            print(f"✅ 请求成功！")
            print(f"📄 响应体（前500字符）:")
            print(response.text[:500])
        else:
            print(f"❌ 请求失败: {response.text}")
            
    except Exception as e:
        print(f"❌ 请求异常: {e}")
    
    print("\n" + "=" * 60)
    print("说明：")
    print("1. 请将 API_KEY 替换为实际的 DeepSeek API Key")
    print("2. 确保拦截器正在运行（端口 8080）")
    print("3. 发送此请求后，查看日志中是否包含 extensions 字段")
    print("4. 日志文件位置：logs/llm_traffic_*.jsonl")

if __name__ == "__main__":
    test_extensions_field()
