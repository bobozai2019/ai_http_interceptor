#!/usr/bin/env python3
"""
LLM Interceptor 端到端测试
测试闭环：启动拦截器 -> 启动 CCSWITCH/ClaudeCode -> 验证日志
"""

import json
import os
import sys
import time
import subprocess
import signal
from pathlib import Path
from datetime import datetime
from typing import Optional, List, Dict, Any

# 配置
LOG_DIR = Path("logs")
CCSWITCH_PATH = Path("D:/tool/AI/ccswitch/cc-switch.exe")
INTERCEPTOR_SCRIPT = Path("interception_script.py")
TEST_TIMEOUT = 60  # 测试超时时间（秒）

class E2ETestRunner:
    """端到端测试运行器"""
    
    def __init__(self):
        self.interceptor_process: Optional[subprocess.Popen] = None
        self.claude_process: Optional[subprocess.Popen] = None
        self.test_log_file: Optional[Path] = None
        self.test_results: List[Dict[str, Any]] = []
        
    def log(self, message: str, level: str = "INFO"):
        """打印日志"""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        print(f"[{timestamp}] [{level}] {message}")
    
    def log_test(self, test_name: str, passed: bool, message: str = ""):
        """记录测试结果"""
        result = {
            "test": test_name,
            "passed": passed,
            "message": message,
            "timestamp": datetime.now().isoformat()
        }
        self.test_results.append(result)
        status = "✅ PASS" if passed else "❌ FAIL"
        self.log(f"{status} {test_name}: {message}", "TEST")
    
    def check_prerequisites(self) -> bool:
        """检查前置条件"""
        self.log("检查前置条件...")
        
        # 检查 Python 版本
        python_version = sys.version_info
        if python_version.major < 3 or (python_version.major == 3 and python_version.minor < 8):
            self.log_test("Prerequisites - Python Version", False, f"需要 Python 3.8+, 当前: {python_version}")
            return False
        self.log_test("Prerequisites - Python Version", True, f"Python {python_version.major}.{python_version.minor}")
        
        # 检查 mitmproxy
        try:
            import mitmproxy
            self.log_test("Prerequisites - mitmproxy", True, f"mitmproxy 已安装")
        except ImportError:
            self.log_test("Prerequisites - mitmproxy", False, "mitmproxy 未安装，请运行: pip install mitmproxy")
            return False
        
        # 检查拦截器脚本
        if not INTERCEPTOR_SCRIPT.exists():
            self.log_test("Prerequisites - Interceptor Script", False, f"拦截器脚本不存在: {INTERCEPTOR_SCRIPT}")
            return False
        self.log_test("Prerequisites - Interceptor Script", True, f"拦截器脚本存在")
        
        # 检查日志目录
        LOG_DIR.mkdir(parents=True, exist_ok=True)
        self.log_test("Prerequisites - Log Directory", True, f"日志目录: {LOG_DIR.absolute()}")
        
        # 检查 CCSWITCH（可选）
        if CCSWITCH_PATH.exists():
            self.log_test("Prerequisites - CCSWITCH", True, f"CCSWITCH 存在: {CCSWITCH_PATH}")
        else:
            self.log_test("Prerequisites - CCSWITCH", False, f"CCSWITCH 不存在: {CCSWITCH_PATH} (可选)")
            self.log("CCSWITCH 不存在，将跳过 ClaudeCode 启动测试", "WARN")
        
        return True
    
    def start_interceptor(self) -> bool:
        """启动拦截器"""
        self.log("启动拦截器...")
        
        try:
            # 使用 mitmdump 启动拦截器
            cmd = [
                sys.executable, "-m", "mitmproxy.tools.dump",
                "-s", str(INTERCEPTOR_SCRIPT),
                "-p", "8080",
                "--set", "ssl_insecure=true"
            ]
            
            self.interceptor_process = subprocess.Popen(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                cwd=Path(__file__).parent
            )
            
            # 等待拦截器启动
            time.sleep(3)
            
            if self.interceptor_process.poll() is None:
                self.log_test("Interceptor - Start", True, "拦截器启动成功，监听端口 8080")
                return True
            else:
                stderr = self.interceptor_process.stderr.read().decode('utf-8', errors='ignore')
                self.log_test("Interceptor - Start", False, f"拦截器启动失败: {stderr}")
                return False
                
        except Exception as e:
            self.log_test("Interceptor - Start", False, f"启动拦截器异常: {e}")
            return False
    
    def stop_interceptor(self):
        """停止拦截器"""
        if self.interceptor_process and self.interceptor_process.poll() is None:
            self.log("停止拦截器...")
            self.interceptor_process.terminate()
            try:
                self.interceptor_process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                self.interceptor_process.kill()
            self.log("拦截器已停止")
    
    def start_claude_code(self) -> bool:
        """启动 ClaudeCode（通过 CCSWITCH 或直接启动）"""
        self.log("启动 ClaudeCode...")
        
        if not CCSWITCH_PATH.exists():
            self.log("CCSWITCH 不存在，跳过 ClaudeCode 启动测试", "WARN")
            self.log_test("ClaudeCode - Start", False, "CCSWITCH 不存在，跳过")
            return False
        
        try:
            # 启动 CCSWITCH
            self.claude_process = subprocess.Popen(
                [str(CCSWITCH_PATH)],
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE
            )
            
            time.sleep(2)
            
            if self.claude_process.poll() is None:
                self.log_test("ClaudeCode - Start", True, "CCSWITCH 启动成功")
                return True
            else:
                self.log_test("ClaudeCode - Start", False, "CCSWITCH 启动失败")
                return False
                
        except Exception as e:
            self.log_test("ClaudeCode - Start", False, f"启动 ClaudeCode 异常: {e}")
            return False
    
    def stop_claude_code(self):
        """停止 ClaudeCode"""
        if self.claude_process and self.claude_process.poll() is None:
            self.log("停止 ClaudeCode...")
            self.claude_process.terminate()
            try:
                self.claude_process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                self.claude_process.kill()
            self.log("ClaudeCode 已停止")
    
    def verify_log_files(self) -> bool:
        """验证日志文件"""
        self.log("验证日志文件...")
        
        # 查找最新的日志文件
        log_files = list(LOG_DIR.glob("llm_traffic_*.jsonl"))
        
        if not log_files:
            self.log_test("Log Verification - Files", False, "没有找到日志文件")
            return False
        
        latest_log = max(log_files, key=os.path.getmtime)
        self.log(f"最新日志文件: {latest_log}")
        
        # 读取并验证日志内容
        try:
            with open(latest_log, 'r', encoding='utf-8') as f:
                lines = f.readlines()
            
            if not lines:
                self.log_test("Log Verification - Content", False, "日志文件为空")
                return False
            
            # 验证日志格式
            valid_entries = 0
            for line in lines:
                try:
                    entry = json.loads(line.strip())
                    if "index" in entry and "timestamp" in entry:
                        valid_entries += 1
                except json.JSONDecodeError:
                    continue
            
            if valid_entries > 0:
                self.log_test("Log Verification - Format", True, f"找到 {valid_entries} 条有效日志")
                return True
            else:
                self.log_test("Log Verification - Format", False, "没有有效的日志条目")
                return False
                
        except Exception as e:
            self.log_test("Log Verification - Read", False, f"读取日志失败: {e}")
            return False
    
    def run_unit_tests(self) -> bool:
        """运行单元测试"""
        self.log("运行单元测试...")
        
        # 导入简单测试
        try:
            # 测试敏感头掩码
            from test_simple import sanitize_headers
            test_headers = {
                "Authorization": "Bearer sk-1234567890abcdef",
                "Content-Type": "application/json"
            }
            sanitized = sanitize_headers(test_headers)
            if "sk-12345***" in sanitized.get("Authorization", ""):
                self.log_test("Unit Test - Sanitize Headers", True)
            else:
                self.log_test("Unit Test - Sanitize Headers", False)
                return False
            
            # 测试 SSE 解析
            from test_simple import parse_sse_stream
            test_sse = """event: content_block_delta
data: {"type":"content_block_delta","index":0,"delta":{"type":"text_delta","text":"你好"}}
"""
            parsed = parse_sse_stream(test_sse)
            if parsed["text_content"] == "你好":
                self.log_test("Unit Test - SSE Parsing", True)
            else:
                self.log_test("Unit Test - SSE Parsing", False)
                return False
            
            return True
            
        except Exception as e:
            self.log_test("Unit Tests", False, f"单元测试失败: {e}")
            return False
    
    def run_full_test(self):
        """运行完整测试流程"""
        self.log("=" * 60)
        self.log("LLM Interceptor 端到端测试开始")
        self.log("=" * 60)
        
        try:
            # 1. 检查前置条件
            if not self.check_prerequisites():
                self.log("前置条件检查失败，终止测试", "ERROR")
                return False
            
            # 2. 运行单元测试
            if not self.run_unit_tests():
                self.log("单元测试失败，终止测试", "ERROR")
                return False
            
            # 3. 启动拦截器
            if not self.start_interceptor():
                self.log("拦截器启动失败，终止测试", "ERROR")
                return False
            
            # 4. 启动 ClaudeCode（可选）
            claude_started = self.start_claude_code()
            
            if claude_started:
                # 等待一段时间让流量被捕获
                self.log("等待流量捕获...")
                time.sleep(10)
            
            # 5. 验证日志文件
            self.verify_log_files()
            
            self.log("=" * 60)
            self.log("测试完成")
            self.log("=" * 60)
            
            return True
            
        finally:
            # 清理
            self.stop_claude_code()
            self.stop_interceptor()
    
    def print_summary(self):
        """打印测试摘要"""
        print("\n" + "=" * 60)
        print("测试结果摘要")
        print("=" * 60)
        
        passed = sum(1 for r in self.test_results if r["passed"])
        total = len(self.test_results)
        
        for result in self.test_results:
            status = "✅" if result["passed"] else "❌"
            print(f"{status} {result['test']}: {result['message']}")
        
        print(f"\n总计: {passed}/{total} 测试通过")
        
        if passed == total:
            print("🎉 所有测试通过！")
        else:
            print("⚠️  部分测试失败，请检查")


def main():
    """主函数"""
    runner = E2ETestRunner()
    
    try:
        runner.run_full_test()
    except KeyboardInterrupt:
        print("\n测试被用户中断")
    except Exception as e:
        print(f"\n测试异常: {e}")
    finally:
        runner.print_summary()


if __name__ == "__main__":
    main()
