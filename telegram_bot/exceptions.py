"""Telegram Bot 异常类"""


class TelegramError(Exception):
    """Telegram Bot 基础异常"""

    pass


class TelegramAPIError(TelegramError):
    """Telegram API 错误"""

    def __init__(self, message: str, error_code: int | None = None, description: str = ""):
        self.error_code = error_code
        self.description = description
        super().__init__(f"{message} (code={error_code}, {description})")


class TelegramNetworkError(TelegramError):
    """网络请求错误"""

    pass


class TelegramTimeoutError(TelegramNetworkError):
    """请求超时"""

    pass


class TelegramRateLimitError(TelegramAPIError):
    """触发速率限制 (429)"""

    def __init__(self, retry_after: int | None = None):
        self.retry_after = retry_after
        super().__init__("Rate limit exceeded", 429, f"Retry after {retry_after}s")


class TelegramUnauthorizedError(TelegramAPIError):
    """未授权 (401)"""

    def __init__(self, description: str = ""):
        super().__init__("Unauthorized", 401, description)


class TelegramForbiddenError(TelegramAPIError):
    """权限不足 (403)"""

    def __init__(self, description: str = ""):
        super().__init__("Forbidden", 403, description)


class TelegramNotFoundError(TelegramAPIError):
    """资源未找到 (404)"""

    def __init__(self, description: str = ""):
        super().__init__("Not Found", 404, description)


class TelegramConflictError(TelegramAPIError):
    """冲突错误 (409)"""

    def __init__(self, description: str = ""):
        super().__init__("Conflict", 409, description)
