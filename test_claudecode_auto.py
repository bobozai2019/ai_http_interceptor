#!/usr/bin/env python3
"""
自动化ClaudeCode测试脚本
通过模拟API请求来触发extensions字段
"""

import requests
import json
import time
from datetime import datetime
import urllib3

# 禁用SSL警告
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# DeepSeek API 配置
API_KEY = "sk-c928b1a67f7a4c1fa49602d8716aef5b"
API_URL = "https://api.deepseek.com/anthropic/v1/messages"

def send_claudecode_style_request(prompt, tool_name, tool_params):
    """发送ClaudeCode风格的请求"""
    request_data = {
        "model": "DeepSeek-V3.2",
        "max_tokens": 1024,
        "messages": [
            {
                "role": "user",
                "content": prompt
            }
        ],
        "extensions": {
            "tool_calls": [
                {
                    "name": tool_name,
                    "parameters": tool_params
                }
            ],
            "mcp_context": {
                "server": tool_name.split('_')[0] if '_' in tool_name else "filesystem",
                "version": "1.0"
            }
        }
    }
    
    try:
        response = requests.post(
            API_URL,
            headers={
                "Authorization": f"Bearer {API_KEY}",
                "Content-Type": "application/json",
                "anthropic-beta": "claude-code-20250219,interleaved-thinking-2025-05-14,prompt-caching-scope-2026-01-05,effort-2025-11-24",
                "x-app": "cli",
                "User-Agent": "claude-cli/2.1.76 (external, cli)"
            },
            json=request_data,
            proxies={
                "http": "http://127.0.0.1:8082",
                "https": "http://127.0.0.1:8082"
            },
            timeout=60,
            verify=False
        )
        
        return response.status_code == 200, response.status_code, response.text[:200]
    except Exception as e:
        return False, 0, str(e)

def main():
    """主测试函数"""
    print("=" * 70)
    print("ClaudeCode Extensions 自动化测试")
    print("=" * 70)
    print(f"开始时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print()
    
    # 测试用例
    test_cases = [
        {
            "name": "文件系统操作 - 列出文件",
            "prompt": "请列出当前目录的所有文件和文件夹",
            "tool": "list_files",
            "params": {"directory": ".", "recursive": False}
        },
        {
            "name": "文件系统操作 - 读取文件",
            "prompt": "请读取interception_script.py文件的内容",
            "tool": "read_file",
            "params": {"path": "interception_script.py"}
        },
        {
            "name": "代码执行 - Python代码",
            "prompt": "请运行这段Python代码并显示结果：import os; print(f'当前目录: {os.getcwd()}')",
            "tool": "execute_code",
            "params": {"language": "python", "code": "import os\nprint(f'当前目录: {os.getcwd()}')"}
        },
        {
            "name": "Git操作 - 查看状态",
            "prompt": "请查看当前Git仓库的状态",
            "tool": "git_status",
            "params": {"path": "."}
        },
        {
            "name": "Git操作 - 查看日志",
            "prompt": "请显示最近5条Git提交记录",
            "tool": "git_log",
            "params": {"limit": 5}
        },
        {
            "name": "多工具链 - 项目分析",
            "prompt": "请分析这个项目的结构，包括：列出所有文件、读取package.json、查看最近的Git提交",
            "tool": "list_files",
            "params": {"directory": ".", "recursive": True}
        }
    ]
    
    # 执行测试
    results = []
    for i, test_case in enumerate(test_cases, 1):
        print(f"测试 {i}/{len(test_cases)}: {test_case['name']}")
        print(f"指令: {test_case['prompt']}")
        print(f"工具: {test_case['tool']}")
        print(f"参数: {json.dumps(test_case['params'], ensure_ascii=False)}")
        
        success, status_code, response = send_claudecode_style_request(
            test_case['prompt'],
            test_case['tool'],
            test_case['params']
        )
        
        if success:
            print(f"✅ 成功 - 状态码: {status_code}")
            print(f"响应: {response}")
        else:
            print(f"❌ 失败 - 状态码: {status_code}")
            print(f"错误: {response}")
        
        results.append({
            "name": test_case['name'],
            "success": success,
            "status_code": status_code
        })
        
        print()
        time.sleep(1)  # 避免请求过快
    
    # 统计结果
    print("=" * 70)
    print("测试结果统计")
    print("=" * 70)
    
    success_count = sum(1 for r in results if r['success'])
    total_count = len(results)
    
    print(f"总测试数: {total_count}")
    print(f"成功数: {success_count}")
    print(f"失败数: {total_count - success_count}")
    print(f"成功率: {success_count/total_count*100:.1f}%")
    print()
    
    print("详细结果:")
    for i, result in enumerate(results, 1):
        status = "✅" if result['success'] else "❌"
        print(f"{status} {i}. {result['name']} (状态码: {result['status_code']})")
    
    print()
    print("=" * 70)
    print("下一步:")
    print("1. 查看拦截器控制台输出，确认extensions字段被显示")
    print("2. 检查日志文件: logs/llm_traffic_*.jsonl")
    print("3. 搜索extensions字段: Get-Content logs\\llm_traffic_*.jsonl | Select-String 'extensions'")
    print("=" * 70)
    print(f"结束时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

if __name__ == "__main__":
    main()