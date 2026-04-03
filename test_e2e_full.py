#!/usr/bin/env python3
"""
端到端测试：模拟完整的请求拦截流程
测试 mitmproxy 是否正确拦截并写入日志
"""

import json
import time
import requests
import subprocess
import sys
from pathlib import Path
from datetime import datetime

LOG_DIR = Path("gui_log")

def check_mitmproxy_running():
    """检查 mitmproxy 是否在运行"""
    try:
        result = subprocess.run(
            ['tasklist', '/FI', 'IMAGENAME eq mitmdump.exe'],
            capture_output=True, text=True, encoding='gbk'
        )
        return 'mitmdump.exe' in result.stdout
    except:
        return False

def check_interceptor_script():
    """检查拦截脚本是否存在"""
    return Path("interception_script.py").exists()

def get_latest_log_file():
    """获取最新的日志文件"""
    log_files = list(LOG_DIR.glob('llm_traffic_*.jsonl'))
    if not log_files:
        return None
    return max(log_files, key=lambda x: x.stat().st_mtime)

def count_log_entries(log_file):
    """统计日志文件中的记录数"""
    if not log_file or not log_file.exists():
        return 0
    with open(log_file, 'r', encoding='utf-8') as f:
        return sum(1 for line in f if line.strip())

def test_direct_write():
    """测试直接写入日志文件"""
    print("\n" + "=" * 60)
    print("测试 1: 直接写入日志文件")
    print("=" * 60)
    
    LOG_DIR.mkdir(parents=True, exist_ok=True)
    log_file = get_latest_log_file()
    
    if not log_file:
        log_file = LOG_DIR / f"llm_traffic_{datetime.now().strftime('%Y%m%d_%H%M%S')}.jsonl"
    
    print(f"📁 日志文件: {log_file}")
    
    before_count = count_log_entries(log_file)
    print(f"📊 写入前记录数: {before_count}")
    
    entry = {
        "index": 999,
        "timestamp": datetime.now().isoformat(),
        "url": "https://api.test.com/direct_write_test",
        "method": "TEST",
        "status_code": 200,
        "request_body": {"test": "direct_write"},
        "response_body": {"result": "success"}
    }
    
    with open(log_file, 'a', encoding='utf-8') as f:
        f.write(json.dumps(entry, ensure_ascii=False) + '\n')
        f.flush()
    
    after_count = count_log_entries(log_file)
    print(f"📊 写入后记录数: {after_count}")
    
    if after_count > before_count:
        print("✅ 直接写入成功！请检查 GUI 是否显示新记录")
        return True
    else:
        print("❌ 直接写入失败")
        return False

def test_api_request():
    """测试通过代理发送 API 请求"""
    print("\n" + "=" * 60)
    print("测试 2: 通过代理发送 API 请求")
    print("=" * 60)
    
    proxies = {
        "http": "http://127.0.0.1:8080",
        "https": "http://127.0.0.1:8080"
    }
    
    test_urls = [
        "https://api.openai.com/v1/models",
        "https://api.deepseek.com/v1/models",
    ]
    
    log_file = get_latest_log_file()
    before_count = count_log_entries(log_file) if log_file else 0
    print(f"📊 请求前记录数: {before_count}")
    
    for url in test_urls:
        try:
            print(f"\n📤 尝试请求: {url}")
            response = requests.get(
                url,
                proxies=proxies,
                timeout=10,
                verify=False
            )
            print(f"   状态码: {response.status_code}")
        except requests.exceptions.ProxyError as e:
            print(f"   ❌ 代理错误: {e}")
            print("   请确保 mitmdump 正在运行: mitmdump -s interception_script.py")
        except requests.exceptions.SSLError as e:
            print(f"   ❌ SSL 错误: {e}")
            print("   请确保已安装 mitmproxy 证书")
        except Exception as e:
            print(f"   ❌ 错误: {type(e).__name__}: {e}")
    
    time.sleep(1)
    
    log_file = get_latest_log_file()
    after_count = count_log_entries(log_file) if log_file else 0
    print(f"\n📊 请求后记录数: {after_count}")
    
    if after_count > before_count:
        print("✅ 请求被拦截并记录！")
        return True
    else:
        print("❌ 请求未被拦截")
        return False

def main():
    print("=" * 60)
    print("LLM Interceptor 端到端测试")
    print("=" * 60)
    
    print(f"\n📁 日志目录: {LOG_DIR.absolute()}")
    
    print("\n📋 环境检查:")
    print(f"   - 拦截脚本存在: {'✅' if check_interceptor_script() else '❌'}")
    print(f"   - mitmdump 运行中: {'✅' if check_mitmproxy_running() else '❌'}")
    
    log_file = get_latest_log_file()
    if log_file:
        print(f"   - 最新日志文件: {log_file.name}")
        print(f"   - 当前记录数: {count_log_entries(log_file)}")
    else:
        print("   - 最新日志文件: 无")
    
    results = []
    
    results.append(("直接写入测试", test_direct_write()))
    results.append(("API 请求测试", test_api_request()))
    
    print("\n" + "=" * 60)
    print("测试结果汇总")
    print("=" * 60)
    for name, passed in results:
        status = "✅ 通过" if passed else "❌ 失败"
        print(f"   {name}: {status}")
    
    print("\n💡 如果 API 请求测试失败，请检查:")
    print("   1. mitmdump 是否正在运行")
    print("      命令: mitmdump -s interception_script.py")
    print("   2. 是否已安装 mitmproxy 证书")
    print("      证书位置: ~/.mitmproxy/mitmproxy-ca-cert.pem")
    print("   3. 代理设置是否正确 (127.0.0.1:8080)")

if __name__ == '__main__':
    import urllib3
    urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
    main()
