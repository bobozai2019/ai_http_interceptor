# ==================== 事件处理 ====================

# 创建拦截器实例并注册
interceptor = LLMInterceptor()
addons = [interceptor]


def done():
    """清理"""
    ctx.log.info("LLM Interceptor stopped.")
