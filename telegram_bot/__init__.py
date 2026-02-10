"""
Telegram Bot API Wrapper

一个轻量级的 Telegram Bot API 封装，支持完整功能：
- 文本消息（Markdown/HTML 格式）
- 图片、文件发送
- 内联键盘按钮
- 消息编辑
- 回调查询处理
"""

from .client import TelegramBot
from .types import (
    Message,
    InlineKeyboard,
    InlineKeyboardButton,
    ReplyKeyboard,
    ReplyKeyboardButton,
    ParseMode,
)
from .exceptions import TelegramError, TelegramAPIError

__version__ = "0.1.0"

__all__ = [
    "TelegramBot",
    "Message",
    "InlineKeyboard",
    "InlineKeyboardButton",
    "ReplyKeyboard",
    "ReplyKeyboardButton",
    "ParseMode",
    "TelegramError",
    "TelegramAPIError",
]
