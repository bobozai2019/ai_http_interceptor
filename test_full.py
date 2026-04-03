#!/usr/bin/env python3
"""
LLM Interceptor 测试用例
测试拦截器的所有功能
"""

import json
import os
import sys
import time
from pathlib import Path
from typing import Dict, Any, List

# 添加项目根目录到路径
sys.path.insert(0, str(Path(__file__).parent))

from interception_script import (
    TARGET_HOSTS,
    LOG_DIR,
    ensure_dir,
    sanitize_headers,
    parse_json_safe,
    extract_stream_content,
    parse_sse_stream
)

class TestLLMInterceptor:
    """LLM Interceptor 测试类"""
    
    def __init__(self):
        self.test_results = []
    
    def log_test(self, test_name: str, passed: bool, message: str = ""):
        """记录测试结果"""
        result = {
            "test": test_name,
            "passed": passed,
            "message": message,
            "timestamp": time.strftime("%Y-%m-%d %H:%M:%S")
        }
        self.test_results.append(result)
        status = "✅ PASS" if passed else "❌ FAIL"
        print(f"{status} {test_name}")
        if message:
            print(f"   {message}")
    
    def test_configuration(self):
        """测试配置项"""
        try:
            # 测试目标域名白名单
            expected_hosts = [
                "api.anthropic.com",
                "api.openai.com", 
                "openai.com",
                "anthropic.com",
                "api.deepseek.com",
                "deepseek.com",
                "generativelanguage.googleapis.com",
                "api.cohere.ai",
                "api.mistral.ai",
                "api.perplexity.ai",
                "claude.ai",
                "chatgpt.com"
            ]
            
            for host in expected_hosts:
                if host not in TARGET_HOSTS:
                    self.log_test("Configuration - Target Hosts", False, f"Missing host: {host}")
                    return
            
            # 测试日志目录
            ensure_dir(LOG_DIR)
            if LOG_DIR.exists() and LOG_DIR.is_dir():
                self.log_test("Configuration - Log Directory", True, f"Log directory exists: {LOG_DIR}")
            else:
                self.log_test("Configuration - Log Directory", False, f"Log directory not created: {LOG_DIR}")
                
        except Exception as e:
            self.log_test("Configuration", False, f"Error: {e}")
    
    def test_utility_functions(self):
        """测试工具函数"""
        try:
            # 测试 sanitize_headers
            test_headers = {
                "Authorization": "Bearer sk-1234567890abcdef",
                "Content-Type": "application/json",
                "X-API-Key": "key-1234567890"
            }
            sanitized = sanitize_headers(test_headers)
            expected_authorization = "Bearer sk-12345***"
            expected_api_key = "key-12345***"
            
            if sanitized["Authorization"] == expected_authorization:
                self.log_test("Utility - Sanitize Headers", True)
            else:
                self.log_test("Utility - Sanitize Headers", False, f"Expected: {expected_authorization}, Got: {sanitized['Authorization']}")
            
            # 测试 parse_json_safe
            test_json = '{"key": "value"}'
            parsed = parse_json_safe(test_json)
            if parsed == {"key": "value"}:
                self.log_test("Utility - Parse JSON Safe (valid)", True)
            else:
                self.log_test("Utility - Parse JSON Safe (valid)", False, f"Expected: {{\"key\": \"value\"}}, Got: {parsed}")
            
            test_invalid = "not json"
            parsed_invalid = parse_json_safe(test_invalid)
            if parsed_invalid == "not json":
                self.log_test("Utility - Parse JSON Safe (invalid)", True)
            else:
                self.log_test("Utility - Parse JSON Safe (invalid)", False, f"Expected: 'not json', Got: {parsed_invalid}")
                
        except Exception as e:
            self.log_test("Utility Functions", False, f"Error: {e}")
    
    def test_sse_parsing(self):
        """测试 SSE 流式响应解析"""
        try:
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
            
            parsed = parse_sse_stream(test_sse)
            expected_thinking = "用户说"
            expected_text = "你好！"
            
            if parsed["thinking_content"] == expected_thinking:
                self.log_test("SSE Parsing - Thinking Content", True)
            else:
                self.log_test("SSE Parsing - Thinking Content", False, f"Expected: '{expected_thinking}', Got: '{parsed['thinking_content']}'")
            
            if parsed["text_content"] == expected_text:
                self.log_test("SSE Parsing - Text Content", True)
            else:
                self.log_test("SSE Parsing - Text Content", False, f"Expected: '{expected_text}', Got: '{parsed['text_content']}'")
                
        except Exception as e:
            self.log_test("SSE Parsing", False, f"Error: {e}")
    
    def test_log_file_creation(self):
        """测试日志文件创建"""
        try:
            # 测试日志目录创建
            ensure_dir(LOG_DIR)
            
            # 检查日志目录
            if LOG_DIR.exists() and LOG_DIR.is_dir():
                # 检查是否有带时间戳的日志文件
                log_files = list(LOG_DIR.glob("llm_traffic_*.jsonl"))
                if log_files:
                    latest_log = max(log_files, key=os.path.getmtime)
                    self.log_test("Log Directory", True, f"Log directory exists: {LOG_DIR}")
                    self.log_test("Log File Pattern", True, f"Log files found: {len(log_files)}")
                else:
                    self.log_test("Log File Pattern", False, "No log files found (expected with timestamp format)")
            else:
                self.log_test("Log Directory", False, f"Log directory not created: {LOG_DIR}")
                
        except Exception as e:
            self.log_test("Log File Creation", False, f"Error: {e}")
    
    def test_extensions_parsing(self):
        """测试 extensions 解析"""
        try:
            test_request_body = json.dumps({
                "model": "DeepSeek-V3.2",
                "messages": [
                    {"role": "user", "content": "你好"}
                ],
                "extensions": {
                    "tool_calls": [
                        {"name": "list_files", "parameters": {"directory": "D:\\tool\\AI\\ccswitch"}}
                    ],
                    "temperature": 0.7,
                    "max_tokens": 1024
                }
            })
            
            # 模拟请求解析
            parsed = parse_json_safe(test_request_body)
            if isinstance(parsed, dict) and "extensions" in parsed:
                extensions = parsed["extensions"]
                if isinstance(extensions, dict):
                    self.log_test("Extensions Parsing", True, f"Extensions parsed successfully: {list(extensions.keys())}")
                else:
                    self.log_test("Extensions Parsing", False, "Extensions is not a dict")
            else:
                self.log_test("Extensions Parsing", False, "No extensions found")
                
        except Exception as e:
            self.log_test("Extensions Parsing", False, f"Error: {e}")
    
    def run_all_tests(self):
        """运行所有测试"""
        print("========================================")
        print("LLM Interceptor 测试套件")
        print("========================================")
        
        self.test_configuration()
        self.test_utility_functions()
        self.test_sse_parsing()
        self.test_log_file_creation()
        self.test_extensions_parsing()
        
        print("========================================")
        print("测试结果汇总")
        print("========================================")
        
        passed = sum(1 for r in self.test_results if r["passed"])
        total = len(self.test_results)
        
        for result in self.test_results:
            status = "✅" if result["passed"] else "❌"
            print(f"{status} {result['test']}: {result['message'] or 'Passed'}")
        
        print(f"\n总计: {passed}/{total} 测试通过")
        
        if passed == total:
            print("🎉 所有测试通过！")
            return True
        else:
            print("⚠️  部分测试失败，请检查")
            return False

if __name__ == "__main__":
    tester = TestLLMInterceptor()
    tester.run_all_tests()
