#!/usr/bin/env python3
"""
LLM Agent 流量拦截器
用于监控 ClaudeCode、OpenCode 等 agent 与大模型 API 的通信

功能：
- 拦截 HTTPS 流量并解密
- 精确捕获请求 headers、body
- 精确捕获响应 content
- 支持流式响应处理
- 输出格式化的 JSONL 日志
"""

import json
import os
import sys
import ssl
import re
from datetime import datetime
from pathlib import Path
from typing import Optional, Dict, Any, List, TYPE_CHECKING

if TYPE_CHECKING:
    from mitmproxy.http import Flow as HTTPFlow

# 检查是否在 mitmproxy 环境中运行
IN_MITMPROXY = 'mitmproxy' in sys.modules or 'mitmdump' in sys.argv[0] if sys.argv else False

if IN_MITMPROXY:
    from mitmproxy import http, ctx
    from mitmproxy.addons import eventstore


# ==================== 配置区域 ====================

# 目标域名白名单（只拦截这些域名的流量）
TARGET_HOSTS = [
    "api.openai.com",
    "openai.com",

    "api.deepseek.com",
    "deepseek.com",
    "generativelanguage.googleapis.com",  # Gemini
    "api.cohere.ai",
    "api.mistral.ai",
    "api.perplexity.ai",
    "claude.ai",
    "chatgpt.com",

    # Anthropic API
    "api.anthropic.com",
    "anthropic.com",

    # AI 代理服务
    "api.aigocode.com",
    "aigocode.com",
]

# 日志输出目录
LOG_DIR = Path("gui_log")
LOG_FILE = LOG_DIR / "llm_traffic_latest.jsonl"

# 是否在终端打印详细信息
VERBOSE = True

# 是否保存完整响应（可能包含大量token数据）
SAVE_FULL_RESPONSE = True

# 要排除的敏感 header（可选掩码）
SENSITIVE_HEADERS = [
    "authorization",
    "x-api-key",
    "api-key",
]


# ==================== 工具函数 ====================

def ensure_dir(path: Path) -> None:
    """确保目录存在"""
    path.mkdir(parents=True, exist_ok=True)


def sanitize_headers(headers: Dict[str, str]) -> Dict[str, str]:
    """对敏感 header 进行掩码处理"""
    result = {}
    for key, value in headers.items():
        if key.lower() in SENSITIVE_HEADERS:
            # 只显示前10个字符
            if len(value) > 10:
                result[key] = value[:10] + "***"
            else:
                result[key] = "***"
        else:
            result[key] = value
    return result


def parse_json_safe(text: str) -> Any:
    """安全解析 JSON，失败返回原始文本"""
    if not text:
        return None
    try:
        return json.loads(text)
    except (json.JSONDecodeError, TypeError):
        return text


def format_json(data: Any, indent: int = 2) -> str:
    """格式化 JSON 输出"""
    if isinstance(data, str):
        data = parse_json_safe(data)
    if data is None:
        return ""
    try:
        return json.dumps(data, indent=indent, ensure_ascii=False)
    except (TypeError, ValueError):
        return str(data)


def extract_messages_from_body(body: str) -> List[Dict]:
    """从请求体中提取 messages（用于分析对话内容）"""
    try:
        data = json.loads(body) if body else {}
        messages = data.get("messages", [])
        return messages
    except:
        return []


def parse_sse_stream(content: str) -> Dict[str, Any]:
    """解析 SSE (Server-Sent Events) 流式响应"""
    result: Dict[str, str] = {
        "type": "streaming",
        "thinking_content": "",
        "text_content": ""
    }
    
    lines = content.split('\n')
    current_event: Optional[Dict[str, str]] = None
    
    for line in lines:
        line = line.strip()
        if not line:
            if current_event:
                current_event = None
            continue
        
        if line.startswith('event:'):
            current_event = {"event": line[6:].strip()}
        elif line.startswith('data:') and current_event is not None:
            data_str = line[5:].strip()
            try:
                data = json.loads(data_str)
                
                # 提取 thinking 内容
                if data.get("type") == "content_block_delta":
                    delta = data.get("delta", {})
                    if delta.get("type") == "thinking_delta":
                        result["thinking_content"] += delta.get("thinking", "")
                    elif delta.get("type") == "text_delta":
                        result["text_content"] += delta.get("text", "")
            except json.JSONDecodeError:
                pass
    
    return result


def extract_stream_content(flow: 'HTTPFlow') -> str:
    """提取流式响应的内容"""
    # 尝试获取已解码的响应内容
    try:
        content = flow.response.get_text(strict=False)
        if content:
            return content
    except:
        pass
    
    # 如果是流式响应，尝试从 chunks 中组装
    if hasattr(flow.response, 'chunks'):
        chunks: List[str] = []
        for chunk in flow.response.chunks:
            if chunk:
                try:
                    chunks.append(chunk.decode('utf-8'))
                except:
                    pass
        return ''.join(chunks)
    
    return ""


# ==================== 主拦截器类 ====================

class LLMInterceptor:
    """LLM API 流量拦截器"""
    
    def __init__(self) -> None:
        ensure_dir(LOG_DIR)
        # 使用 "w" 模式清空文件内容
        self.log_file = open(LOG_FILE, "w", encoding="utf-8")
        self.request_count = 0
        self._print("🚀 LLM Interceptor 启动完成")
        self._print(f"📁 日志文件: {LOG_FILE.absolute()}")
        self._print(f"🎯 目标域名: {', '.join(TARGET_HOSTS)}")
    
    def _print(self, msg: str) -> None:
        """打印信息到 mitmproxy 控制台"""
        if VERBOSE and IN_MITMPROXY:
            ctx.log.info(msg)
    
    def _log(self, data: Dict[str, Any]) -> None:
        """写入日志文件"""
        try:
            formatted_data = self._format_log_data(data)
            self.log_file.write(json.dumps(formatted_data, ensure_ascii=False) + "\n")
            self.log_file.flush()
        except Exception as e:
            if IN_MITMPROXY:
                ctx.log.error(f"写入日志失败: {e}")
    
    def _format_log_data(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """格式化日志数据，对 body 字段进行 JSON 解析和格式化"""
        result: Dict[str, Any] = {}
        for key, value in data.items():
            if key in ("request_body", "response_body") and isinstance(value, str):
                parsed = parse_json_safe(value)
                if isinstance(parsed, (dict, list)):
                    result[key] = parsed
                else:
                    result[key] = value
            else:
                result[key] = value
        return result
    
    def request(self, flow: 'HTTPFlow') -> None:
        """拦截请求"""
        host = flow.request.pretty_host
        
        # 检查是否为目标域名
        if not any(target in host for target in TARGET_HOSTS):
            return
        
        self.request_count += 1
        request_id = f"[#{self.request_count}]"
        
        self._print(f"\n{'='*60}")
        self._print(f"{request_id} 📤 请求 - {host}")
        self._print(f"{'='*60}")
        
        # 提取请求信息
        url = flow.request.url
        method = flow.request.method
        headers: Dict[str, str] = sanitize_headers(dict(flow.request.headers))
        
        # 获取请求体
        request_body = ""
        try:
            request_body = flow.request.get_text(strict=False)
        except:
            pass
        
        # 打印关键信息
        self._print(f"📍 URL: {url}")
        self._print(f"📝 Method: {method}")
        self._print(f"📋 Headers:")
        for k, v in headers.items():
            self._print(f"   {k}: {v}")
        
        if request_body:
            # 尝试解析并格式化 JSON
            parsed = parse_json_safe(request_body)
            if isinstance(parsed, dict):
                self._print(f"📄 Request Body:")
                # 特别显示 messages
                if "messages" in parsed:
                    self._print(f"   💬 Messages ({len(parsed['messages'])} 条):")
                    for i, msg in enumerate(parsed["messages"][:3]):  # 只显示前3条
                        role = msg.get("role", "unknown")
                        content = msg.get("content", "")
                        if isinstance(content, str):
                            content_preview = content[:200] + "..." if len(content) > 200 else content
                        else:
                            content_preview = str(content)[:200]
                        self._print(f"      [{i+1}] {role}: {content_preview}")
                    if len(parsed["messages"]) > 3:
                        self._print(f"      ... 还有 {len(parsed['messages']) - 3} 条消息")
                
                # 显示 model
                if "model" in parsed:
                    self._print(f"   🤖 Model: {parsed['model']}")
                
                # 显示 extensions
                if "extensions" in parsed:
                    self._print(f"   🔧 Extensions:")
                    extensions = parsed["extensions"]
                    if isinstance(extensions, dict):
                        for key, value in extensions.items():
                            value_str = str(value)
                            preview = value_str[:100] + "..." if len(value_str) > 100 else value_str
                            self._print(f"      {key}: {preview}")
                    else:
                        preview = str(extensions)[:100] + "..." if len(str(extensions)) > 100 else str(extensions)
                        self._print(f"      {preview}")
            else:
                self._print(f"📄 Request Body: {request_body[:500]}")
        
        # 存储到 flow 供 response 使用
        flow.metadata["intercepted"] = True
        flow.metadata["request_time"] = datetime.now().isoformat()
        flow.metadata["request_headers"] = headers
        flow.metadata["request_body"] = request_body
    
    def response(self, flow: 'HTTPFlow') -> None:
        """拦截响应"""
        # 检查是否是我们拦截的请求
        if not flow.metadata.get("intercepted"):
            return
        
        host = flow.request.pretty_host
        request_id = f"[#{self.request_count}]"
        
        self._print(f"\n{'='*60}")
        self._print(f"{request_id} 📥 响应 - {host}")
        self._print(f"{'='*60}")
        
        # 提取响应信息
        status_code = flow.response.status_code
        response_headers: Dict[str, str] = dict(flow.response.headers)
        
        # 获取响应内容
        response_body = ""
        is_streaming = False
        try:
            response_body = flow.response.get_text(strict=False)
        except:
            response_body = extract_stream_content(flow)
        
        # 检测是否为 SSE 流式响应
        content_type = response_headers.get("content-type", "")
        if "text/event-stream" in content_type or "event:" in response_body:
            is_streaming = True
        
        # 打印关键信息
        self._print(f"📊 Status: {status_code}")
        self._print(f"🌊 Streaming: {'是' if is_streaming else '否'}")
        self._print(f"📋 Headers:")
        for k, v in response_headers.items():
            self._print(f"   {k}: {v}")
        print("!!!!!!!!!!!!!!!!!=====================",response_headers)
        parsed_response: Optional[Dict[str, Any]] = None
        if response_body:
            if is_streaming:
                # 解析 SSE 流式响应
                parsed_response = parse_sse_stream(response_body)
                self._print(f"📄 SSE 响应解析:")
                
                # 显示所有字段
                for key, value in parsed_response.items():
                    if isinstance(value, (dict, list)):
                        try:
                            formatted = json.dumps(value, indent=4, ensure_ascii=False)
                            preview = formatted[:500] + "..." if len(formatted) > 500 else formatted
                            self._print(f"   {key}:")
                            for line in preview.split('\n')[:10]:  # 只显示前10行
                                self._print(f"      {line}")
                        except:
                            self._print(f"   {key}: {str(value)[:200]}")
                    else:
                        value_str = str(value)
                        preview = value_str[:300] + "..." if len(value_str) > 300 else value_str
                        self._print(f"   {key}: {preview}")
            else:
                # 尝试解析并格式化 JSON
                parsed = parse_json_safe(response_body)
                if isinstance(parsed, dict):
                    parsed_response = parsed
                    self._print(f"📄 Response Body:")
                    
                    # 显示所有字段
                    for key, value in parsed.items():
                        if key == "content":
                            content = value
                            if isinstance(content, list):
                                self._print(f"   📦 Content (数组, {len(content)} 项):")
                                for i, item in enumerate(content[:2]):  # 只显示前2项
                                    item_type = item.get("type", "unknown")
                                    if item_type == "text":
                                        text = item.get("text", "")[:200]
                                        self._print(f"      [{i+1}] text: {text}...")
                                    else:
                                        self._print(f"      [{i+1}] {item_type}: {str(item)[:100]}...")
                            elif isinstance(content, str):
                                preview = content[:300] + "..." if len(content) > 300 else content
                                self._print(f"   📝 Content: {preview}")
                        elif isinstance(value, (dict, list)):
                            try:
                                formatted = json.dumps(value, indent=4, ensure_ascii=False)
                                preview = formatted[:500] + "..." if len(formatted) > 500 else formatted
                                self._print(f"   {key}:")
                                for line in preview.split('\n')[:10]:  # 只显示前10行
                                    self._print(f"      {line}")
                            except:
                                self._print(f"   {key}: {str(value)[:200]}")
                        else:
                            value_str = str(value)
                            preview = value_str[:300] + "..." if len(value_str) > 300 else value_str
                            self._print(f"   {key}: {preview}")
                else:
                    # 非 JSON 格式（如流式响应的原始数据）
                    preview = response_body[:500]
                    self._print(f"📄 Response (raw): {preview}...")
        
        # 构建日志数据
        log_data: Dict[str, Any] = {
            "index": self.request_count,
            "timestamp": datetime.now().isoformat(),
            "request_time": flow.metadata.get("request_time"),
            "url": flow.request.url,
            "method": flow.request.method,
            "status_code": status_code,
            "is_streaming": is_streaming,
            "request_headers": flow.metadata.get("request_headers"),
            "request_body": flow.metadata.get("request_body"),
            "response_headers": response_headers,
        }
        
        # 根据是否为流式响应保存不同的数据
        if is_streaming and parsed_response:
            log_data["response_body"] = parsed_response
        else:
            log_data["response_body"] = response_body if SAVE_FULL_RESPONSE else response_body[:1000]
        
        self._log(log_data)
        self._print(f"\n✅ 已保存到日志 (index: {self.request_count})")
    
    def error(self, flow: 'HTTPFlow') -> None:
        """处理错误"""
        if flow.metadata.get("intercepted"):
            self._print(f"\n❌ 请求错误: {flow.error}")


# ==================== 事件处理 ====================

# 只在 mitmproxy 环境中创建实例
if IN_MITMPROXY:
    interceptor = LLMInterceptor()
    addons = [interceptor]
    
    def done() -> None:
        """清理"""
        ctx.log.info("LLM Interceptor stopped.")
