"""
错误处理模块 - 统一处理各类异常
作用：集中管理错误分类、错误消息、重试逻辑
"""

from enum import Enum
from typing import Optional


class ErrorType(Enum):
    """错误类型枚举"""
    NETWORK = "network"  # 网络错误
    TIMEOUT = "timeout"  # 超时错误
    AUTH = "auth"  # 认证错误
    RATE_LIMIT = "rate_limit"  # 速率限制
    API = "api"  # API错误
    PARAM = "param"  # 参数错误
    UNKNOWN = "unknown"  # 未知错误


class APIError(Exception):
    """自定义API异常"""

    def __init__(
            self,
            error_type: ErrorType,
            message: str,
            original_error: Optional[Exception] = None,
            status_code: Optional[int] = None,
            retry_after: Optional[int] = None
    ):
        self.error_type = error_type
        self.message = message
        self.original_error = original_error
        self.status_code = status_code
        self.retry_after = retry_after
        super().__init__(message)

    def user_message(self) -> str:
        """返回用户友好的错误消息"""
        messages = {
            ErrorType.NETWORK: "网络连接失败，请检查网络后重试",
            ErrorType.TIMEOUT: "请求超时，请稍后重试",
            ErrorType.AUTH: "API密钥无效，请检查配置",
            ErrorType.RATE_LIMIT: f"请求过于频繁，请等待{self.retry_after}秒后重试",
            ErrorType.API: f"API服务异常: {self.message}",
            ErrorType.PARAM: "请求参数错误，请检查输入",
            ErrorType.UNKNOWN: f"发生未知错误: {self.message}"
        }
        return messages.get(self.error_type, messages[ErrorType.UNKNOWN])

    def should_retry(self) -> bool:
        """判断该错误是否应该重试"""
        retry_types = [ErrorType.NETWORK, ErrorType.TIMEOUT, ErrorType.RATE_LIMIT]
        return self.error_type in retry_types


def handle_exception(e: Exception) -> APIError:
    """将普通异常转换为APIError"""
    if isinstance(e, APIError):
        return e

    # 根据异常类型分类
    import requests
    if isinstance(e, requests.exceptions.Timeout):
        return APIError(ErrorType.TIMEOUT, "请求超时", original_error=e)
    elif isinstance(e, requests.exceptions.ConnectionError):
        return APIError(ErrorType.NETWORK, "网络连接失败", original_error=e)
    elif isinstance(e, requests.exceptions.HTTPError):
        if e.response.status_code == 401:
            return APIError(ErrorType.AUTH, "认证失败", original_error=e, status_code=401)
        elif e.response.status_code == 429:
            retry_after = int(e.response.headers.get('Retry-After', 30))
            return APIError(ErrorType.RATE_LIMIT, "请求频率超限",
                            original_error=e, status_code=429, retry_after=retry_after)
        return APIError(ErrorType.API, str(e), original_error=e,
                        status_code=e.response.status_code)
    else:
        return APIError(ErrorType.UNKNOWN, str(e), original_error=e)