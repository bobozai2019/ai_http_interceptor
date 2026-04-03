#!/usr/bin/env python3
"""
测试 LLM Agent 流量拦截器
模拟发送请求到 LLM API 并验证拦截功能
"""

import json
import os
import sys
import time
import subprocess
import signal
import requests
from pathlib import Path

# 配置
PROXY_PORT = 8888
PROXY_URL = f"http://127.0.0.1:{PROXY_PORT}"
LOG_FILE = Path("logs/llm_traffic.jsonl")

def cleanup():
    """清理进程"""
    print("\n🧹 清理测试环境...")
    # 查找并停止 mitmdump 进程
    try:
        subprocess.run(["pkill", "-f", "mitmdump"], stderr=subprocess.DEVNULL)
        time.sleep(1)
    except:
        pass

def start_proxy():
    """启动代理服务器"""
    print("🚀 启动 MITM 代理服务器...")
    
    # 确保日志目录存在
    LOG_FILE.parent.mkdir(parents=True, exist_ok=True)
    
    # 启动 mitmdump
    process = subprocess.Popen(
        ["mitmdump", "-s", "interception_script.py", "-p", str(PROXY_PORT), "--quiet"],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        cwd=Path(__file__).parent
    )
    
    # 等待代理启动
    time.sleep(3)
    
    # 检查进程是否还在运行
    if process.poll() is not None:
        stdout, stderr = process.communicate()
        print(f"❌ 代理启动失败:")
        print(f"stdout: {stdout.decode()}")
        print(f"stderr: {stderr.decode()}")
        return None
    
    print(f"✅ 代理已启动 (端口 {PROXY_PORT})")
    return process

def test_http_request():
    """测试 HTTP 请求"""
    print("\n📤 发送测试请求到 api.openai.com...")
    
    # 设置代理
    proxies = {
        "http": PROXY_URL,
        "https": PROXY_URL
    }
    
    # 尝试发送请求（使用公开的 API 端点）
    # 注意：我们只发送元数据请求，不会产生实际费用
    test_urls = [
        # OpenAI Models 列表（公开端点）
        ("https://api.openai.com/v1/models", "GET"),
        # Anthropic 元数据（可能需要 API key，这里只测试连接）
    ]
    
    for url, method in test_urls:
        try:
            print(f"   尝试: {method} {url}")
            response = requests.request(
                method=method,
                url=url,
                proxies=proxies,
                timeout=10,
                headers={
                    "User-Agent": "LLM-Interceptor-Test/1.0"
                }
            )
            print(f"   ✅ 状态码: {response.status_code}")
            break  # 成功就退出
        except requests.exceptions.RequestException as e:
            print(f"   ⚠️ 请求失败: {e}")
            continue

def test_llm_api_request():
    """测试 LLM API 请求（需要模拟）"""
    print("\n📤 发送模拟 LLM API 请求...")
    
    # 构造一个假的 API 请求来测试拦截器
    # 不会真正发送到 API，只是为了测试日志记录
    
    proxies = {
        "http": PROXY_URL,
        "https": PROXY_URL
    }
    
    # 模拟 Anthropic API 请求格式
    # 我们发送到 httpbin.org 作为测试（它会返回我们发送的内容）
    test_payload = {
        "model": "claude-3-opus-20240229",
        "messages": [
            {"role": "user", "content": "Hello, this is a test message"}
        ],
        "max_tokens": 100
    }
    
    try:
        # 使用 httpbin.org 来测试（它会 echo 我们的请求）
        response = requests.post(
            "https://httpbin.org/post",
            proxies=proxies,
            json=test_payload,
            headers={
                "Content-Type": "application/json",
                "x-api-key": "sk-test-key-12345",  # 模拟 API key
                "anthropic-version": "2023-06-01"
            },
            timeout=15
        )
        
        print(f"   ✅ 状态码: {response.status_code}")
        print(f"   📄 响应大小: {len(response.text)} 字符")
        
    except Exception as e:
        print(f"   ⚠️ 请求失败: {e}")

def check_logs():
    """检查日志文件"""
    print("\n📋 检查日志文件...")
    
    if not LOG_FILE.exists():
        print("   ❌ 日志文件不存在")
        return
    
    # 读取日志
    with open(LOG_FILE, "r", encoding="utf-8") as f:
        lines = f.readlines()
    
    print(f"   📊 日志条目数: {len(lines)}")
    
    if lines:
        print("\n   === 最新日志条目 ===")
        last_log = json.loads(lines[-1])
        
        print(f"   URL: {last_log.get('url', 'N/A')}")
        print(f"   Method: {last_log.get('method', 'N/A')}")
        print(f"   Status: {last_log.get('status_code', 'N/A')}")
        
        print(f"\n   Request Headers:")
        req_headers = last_log.get('request_headers', {})
        for k, v in list(req_headers.items())[:5]:  # 只显示前5个
            print(f"      {k}: {v}")
        
        print(f"\n   Request Body (预览):")
        req_body = last_log.get('request_body', '')
        if req_body:
            try:
                body_json = json.loads(req_body)
                print(f"      {json.dumps(body_json, indent=6, ensure_ascii=False)[:500]}")
            except:
                print(f"      {req_body[:200]}")
        
        print(f"\n   Response Body (预览):")
        resp_body = last_log.get('response_body', '')
        if resp_body:
            print(f"      {resp_body[:300]}...")
        
        print("\n   ✅ 日志记录成功！")
    else:
        print("   ⚠️ 日志文件为空")

def main():
    print("=" * 60)
    print("🧪 LLM Agent 流量拦截器测试")
    print("=" * 60)
    
    # 清理
    cleanup()
    
    # 启动代理
    proxy_process = start_proxy()
    if not proxy_process:
        print("❌ 测试失败：无法启动代理")
        sys.exit(1)
    
    try:
        # 等待代理完全就绪
        time.sleep(2)
        
        # 测试 HTTP 请求
        test_http_request()
        
        # 等待日志写入
        time.sleep(2)
        
        # 检查日志
        check_logs()
        
    except KeyboardInterrupt:
        print("\n⚠️ 测试被中断")
    finally:
        # 停止代理
        print("\n🛑 停止代理服务器...")
        proxy_process.terminate()
        try:
            proxy_process.wait(timeout=5)
        except subprocess.TimeoutExpired:
            proxy_process.kill()
        print("✅ 测试完成")

if __name__ == "__main__":
    main()
