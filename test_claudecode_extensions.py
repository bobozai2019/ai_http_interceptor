#!/usr/bin/env python3
"""
模拟ClaudeCode工具调用场景
触发extensions字段的发送
"""

import requests
import json
from datetime import datetime
import urllib3

# 禁用SSL警告
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# DeepSeek API 配置
API_KEY = "sk-c928b1a67f7a4c1fa49602d8716aef5b"
API_URL = "https://api.deepseek.com/anthropic/v1/messages"

def trigger_tool_call():
    """触发工具调用场景"""
    print("=" * 60)
    print("模拟ClaudeCode工具调用场景")
    print("=" * 60)
    
    # 场景1: 文件系统操作
    print("\n📁 场景1: 文件系统操作")
    file_operation_request = {
        "model": "DeepSeek-V3.2",
        "max_tokens": 1024,
        "messages": [
            {
                "role": "user",
                "content": "请列出当前目录的文件"
            }
        ],
        "extensions": {
            "tool_calls": [
                {
                    "name": "list_files",
                    "parameters": {
                        "directory": ".",
                        "recursive": False
                    }
                }
            ],
            "mcp_context": {
                "server": "filesystem",
                "version": "1.0"
            }
        }
    }
    
    send_request(file_operation_request, "文件系统操作")
    
    # 场景2: 代码执行
    print("\n💻 场景2: 代码执行")
    code_execution_request = {
        "model": "DeepSeek-V3.2",
        "max_tokens": 1024,
        "messages": [
            {
                "role": "user",
                "content": "运行这段Python代码: print('Hello World')"
            }
        ],
        "extensions": {
            "tool_calls": [
                {
                    "name": "execute_code",
                    "parameters": {
                        "language": "python",
                        "code": "print('Hello World')"
                    }
                }
            ],
            "mcp_context": {
                "server": "code-executor",
                "version": "1.0"
            }
        }
    }
    
    send_request(code_execution_request, "代码执行")
    
    # 场景3: Git操作
    print("\n🔧 场景3: Git操作")
    git_operation_request = {
        "model": "DeepSeek-V3.2",
        "max_tokens": 1024,
        "messages": [
            {
                "role": "user",
                "content": "查看当前Git状态"
            }
        ],
        "extensions": {
            "tool_calls": [
                {
                    "name": "git_status",
                    "parameters": {
                        "path": "."
                    }
                }
            ],
            "mcp_context": {
                "server": "git",
                "version": "1.0"
            }
        }
    }
    
    send_request(git_operation_request, "Git操作")
    
    # 场景4: 多工具链调用
    print("\n🔗 场景4: 多工具链调用")
    multi_tool_request = {
        "model": "DeepSeek-V3.2",
        "max_tokens": 1024,
        "messages": [
            {
                "role": "user",
                "content": "分析项目结构并生成文档"
            }
        ],
        "extensions": {
            "tool_calls": [
                {
                    "name": "list_files",
                    "parameters": {
                        "directory": ".",
                        "recursive": True
                    }
                },
                {
                    "name": "read_file",
                    "parameters": {
                        "path": "README.md"
                    }
                },
                {
                    "name": "git_log",
                    "parameters": {
                        "limit": 10
                    }
                }
            ],
            "mcp_context": {
                "servers": ["filesystem", "git"],
                "version": "1.0"
            }
        }
    }
    
    send_request(multi_tool_request, "多工具链调用")

def send_request(request_data, scenario_name):
    """发送请求并显示结果"""
    print(f"\n📤 发送请求: {scenario_name}")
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
            print(f"✅ {scenario_name} 请求成功！")
            print(f"📄 响应体（前300字符）:")
            print(response.text[:300])
        else:
            print(f"❌ {scenario_name} 请求失败: {response.text}")
            
    except Exception as e:
        print(f"❌ {scenario_name} 请求异常: {e}")

if __name__ == "__main__":
    trigger_tool_call()
    print("\n" + "=" * 60)
    print("说明：")
    print("1. 这些请求模拟了ClaudeCode在不同场景下的工具调用")
    print("2. 每个场景都包含extensions字段和tool_calls")
    print("3. 请查看日志文件确认extensions字段被正确捕获")
    print("4. 日志文件位置：logs/llm_traffic_*.jsonl")
    print("=" * 60)