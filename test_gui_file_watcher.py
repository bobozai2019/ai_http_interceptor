#!/usr/bin/env python3
"""
测试 GUI 文件监听功能
直接向日志文件写入测试数据，验证 GUI 是否能检测到变化
"""

import json
import time
from pathlib import Path
from datetime import datetime

LOG_DIR = Path("gui_log")

def get_latest_log_file():
    """获取最新的日志文件"""
    log_files = list(LOG_DIR.glob('llm_traffic_*.jsonl'))
    if not log_files:
        # 创建一个新的日志文件
        log_file = LOG_DIR / f"llm_traffic_{datetime.now().strftime('%Y%m%d_%H%M%S')}.jsonl"
        return log_file
    return max(log_files, key=lambda x: x.stat().st_mtime)

def create_test_log_entry(index):
    """创建测试日志条目"""
    return {
        "index": index,
        "timestamp": datetime.now().isoformat(),
        "request_time": datetime.now().isoformat(),
        "url": "https://api.test.com/v1/chat/completions",
        "method": "POST",
        "status_code": 200,
        "is_streaming": False,
        "request_headers": {
            "Content-Type": "application/json",
            "Authorization": "Bearer test-***"
        },
        "request_body": {
            "model": "test-model",
            "messages": [
                {"role": "user", "content": f"测试消息 #{index}"}
            ]
        },
        "response_headers": {
            "content-type": "application/json"
        },
        "response_body": {
            "choices": [
                {
                    "message": {
                        "role": "assistant",
                        "content": f"测试响应 #{index}"
                    }
                }
            ]
        }
    }

def main():
    print("=" * 60)
    print("GUI 文件监听测试")
    print("=" * 60)
    
    # 确保目录存在
    LOG_DIR.mkdir(parents=True, exist_ok=True)
    
    # 获取或创建日志文件
    log_file = get_latest_log_file()
    print(f"\n📁 日志文件: {log_file}")
    
    # 读取当前记录数
    current_count = 0
    if log_file.exists():
        with open(log_file, 'r', encoding='utf-8') as f:
            current_count = sum(1 for line in f if line.strip())
    print(f"📊 当前记录数: {current_count}")
    
    # 写入测试数据
    print("\n开始写入测试数据...")
    for i in range(3):
        entry = create_test_log_entry(current_count + i + 1)
        
        with open(log_file, 'a', encoding='utf-8') as f:
            f.write(json.dumps(entry, ensure_ascii=False) + '\n')
            f.flush()
        
        print(f"  ✓ 写入测试记录 #{current_count + i + 1}")
        time.sleep(0.5)  # 给 GUI 时间检测变化
    
    print("\n" + "=" * 60)
    print("测试完成！请检查 GUI 是否显示了新的记录")
    print("=" * 60)
    print(f"\n如果 GUI 没有显示新记录，请在 GUI 的 Python 控制台执行:")
    print("  viewer.refresh_data()")
    print("\n或者检查 GUI 日志文件 gui_viewer.log 中的监听信息")

if __name__ == '__main__':
    main()
