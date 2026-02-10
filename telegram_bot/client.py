"""Telegram Bot API 客户端"""

from __future__ import annotations

import json
import mimetypes
import time
from pathlib import Path
from typing import Any, BinaryIO, Callable
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

from .exceptions import *
from .types import (
    CallbackQuery,
    ChatAction,
    InlineKeyboard,
    Message,
    ParseMode,
    SendOptions,
    Update,
)


class TelegramBot:
    """Telegram Bot API 客户端"""

    API_BASE = "https://api.telegram.org/bot"

    def __init__(
        self,
        token: str,
        timeout: float = 10.0,
        default_parse_mode: ParseMode | None = None,
    ):
        """
        初始化 Bot

        Args:
            token: Bot Token (从 BotFather 获取)
            timeout: 请求超时时间（秒）
            default_parse_mode: 默认解析模式
        """
        self.token = token
        self.timeout = timeout
        self.default_parse_mode = default_parse_mode
        self._base_url = f"{self.API_BASE}{token}"
        self._offset: int | None = None

    def _request(
        self,
        method: str,
        data: dict[str, Any] | None = None,
        files: dict[str, BinaryIO | tuple] | None = None,
        multipart: bool = False,
    ) -> dict:
        """
        发送 API 请求

        Args:
            method: API 方法名
            data: 请求数据
            files: 上传文件
            multipart: 是否使用 multipart/form-data

        Returns:
            API 响应数据
        """
        url = f"{self._base_url}/{method}"

        if files or multipart:
            # 使用 multipart/form-data
            boundary = f"----TelegramFormBoundary{int(time.time() * 1000)}"
            body = self._encode_multipart(data or {}, files or {}, boundary)

            headers = {
                "Content-Type": f"multipart/form-data; boundary={boundary}",
            }
            req = Request(url, data=body.encode("utf-8"), headers=headers, method="POST")
        elif data:
            # 使用 application/json 或 application/x-www-form-urlencoded
            body = json.dumps(data).encode("utf-8")
            headers = {"Content-Type": "application/json"}
            req = Request(url, data=body, headers=headers, method="POST")
        else:
            req = Request(url, method="GET")

        try:
            with urlopen(req, timeout=self.timeout) as resp:
                result = json.loads(resp.read().decode("utf-8"))
        except HTTPError as e:
            self._handle_http_error(e)
            raise
        except URLError as e:
            raise TelegramNetworkError(f"Network error: {e.reason}") from e
        except TimeoutError:
            raise TelegramTimeoutError(f"Request timeout after {self.timeout}s")

        if not result.get("ok"):
            error_code = result.get("error_code")
            description = result.get("description", "")
            self._handle_api_error(error_code, description)

        return result.get("result", {})

    def _encode_multipart(
        self,
        data: dict[str, Any],
        files: dict[str, BinaryIO | tuple],
        boundary: str,
    ) -> str:
        """编码 multipart/form-data"""
        lines = []

        # 添加普通字段
        for key, value in data.items():
            lines.append(f"--{boundary}")
            lines.append(f'Content-Disposition: form-data; name="{key}"')
            lines.append("")
            lines.append(str(value))

        # 添加文件
        for key, file_data in files.items():
            lines.append(f"--{boundary}")

            if isinstance(file_data, tuple):
                filename, content, content_type = file_data
            else:
                content = file_data.read()
                filename = getattr(file_data, "name", "file")
                content_type = mimetypes.guess_type(filename)[0] or "application/octet-stream"

            lines.append(
                f'Content-Disposition: form-data; name="{key}"; filename="{filename}"'
            )
            lines.append(f"Content-Type: {content_type}")
            lines.append("")
            lines.append(content.decode("utf-8", errors="ignore") if isinstance(content, bytes) else str(content))

        lines.append(f"--{boundary}--")
        lines.append("")
        return "\r\n".join(lines)

    def _handle_http_error(self, error: HTTPError) -> None:
        """处理 HTTP 错误"""
        if error.code == 401:
            raise TelegramUnauthorizedError()
        elif error.code == 403:
            raise TelegramForbiddenError()
        elif error.code == 404:
            raise TelegramNotFoundError()
        elif error.code == 409:
            raise TelegramConflictError()
        elif error.code == 429:
            retry_after = error.headers.get("Retry-After")
            raise TelegramRateLimitError(int(retry_after) if retry_after else None)
        else:
            raise TelegramAPIError(f"HTTP error: {error.code}", error.code)

    def _handle_api_error(self, error_code: int | None, description: str) -> None:
        """处理 API 错误"""
        if error_code == 401:
            raise TelegramUnauthorizedError(description)
        elif error_code == 403:
            raise TelegramForbiddenError(description)
        elif error_code == 404:
            raise TelegramNotFoundError(description)
        elif error_code == 429:
            raise TelegramRateLimitError()
        else:
            raise TelegramAPIError(description, error_code, description)

    # ==================== 基础方法 ====================

    def get_me(self) -> dict:
        """获取 Bot 信息"""
        return self._request("getMe")

    def get_updates(
        self,
        offset: int | None = None,
        limit: int = 100,
        timeout: int = 0,
        allowed_updates: list[str] | None = None,
    ) -> list[dict]:
        """
        获取更新（长轮询）

        Args:
            offset: 更新偏移量
            limit: 最多返回更新数（1-100）
            timeout: 长轮询超时（秒）
            allowed_updates: 允许的更新类型
        """
        data = {"limit": limit, "timeout": timeout}
        if offset is not None:
            data["offset"] = offset
        if allowed_updates:
            data["allowed_updates"] = allowed_updates

        return self._request("getUpdates", data)

    def set_webhook(
        self,
        url: str,
        certificate: Path | BinaryIO | None = None,
        max_connections: int = 40,
        allowed_updates: list[str] | None = None,
        drop_pending_updates: bool = False,
        secret_token: str | None = None,
    ) -> bool:
        """设置 Webhook"""
        data = {
            "url": url,
            "max_connections": max_connections,
            "drop_pending_updates": drop_pending_updates,
        }
        if allowed_updates:
            data["allowed_updates"] = allowed_updates
        if secret_token:
            data["secret_token"] = secret_token

        if certificate:
            if isinstance(certificate, Path):
                with open(certificate, "rb") as f:
                    files = {"certificate": (certificate.name, f.read())}
            else:
                files = {"certificate": certificate}
            return self._request("setWebhook", data, files=files)

        return self._request("setWebhook", data)

    def delete_webhook(self, drop_pending_updates: bool = False) -> bool:
        """删除 Webhook"""
        return self._request("deleteWebhook", {"drop_pending_updates": drop_pending_updates})

    def get_webhook_info(self) -> dict:
        """获取 Webhook 信息"""
        return self._request("getWebhookInfo")

    # ==================== 消息发送 ====================

    def send_message(
        self,
        chat_id: int | str,
        text: str,
        *,
        parse_mode: ParseMode | str | None = None,
        disable_web_page_preview: bool = False,
        disable_notification: bool = False,
        reply_to_message_id: int | None = None,
        reply_markup: InlineKeyboard | ReplyKeyboard | None = None,
        protect_content: bool = False,
        message_thread_id: int | None = None,
    ) -> dict:
        """
        发送文本消息

        Args:
            chat_id: 聊天 ID
            text: 消息文本
            parse_mode: 解析模式 (Markdown/HTML)
            disable_web_page_preview: 禁用链接预览
            disable_notification: 静默发送
            reply_to_message_id: 回复消息 ID
            reply_markup: 键盘
            protect_content: 保护内容（禁止转发）
            message_thread_id: 话题 ID（用于群组）

        Returns:
            发送的消息对象
        """
        if parse_mode is None:
            parse_mode = self.default_parse_mode

        data = {
            "chat_id": chat_id,
            "text": text,
            "disable_web_page_preview": disable_web_page_preview,
            "disable_notification": disable_notification,
            "protect_content": protect_content,
        }

        if isinstance(parse_mode, ParseMode):
            data["parse_mode"] = parse_mode.value
        elif parse_mode:
            data["parse_mode"] = parse_mode

        if reply_to_message_id:
            data["reply_to_message_id"] = reply_to_message_id
        if reply_markup:
            data["reply_markup"] = reply_markup.to_dict()
        if message_thread_id:
            data["message_thread_id"] = message_thread_id

        return self._request("sendMessage", data)

    def edit_message_text(
        self,
        chat_id: int | str | None = None,
        message_id: int | None = None,
        inline_message_id: str | None = None,
        text: str = "",
        *,
        parse_mode: ParseMode | str | None = None,
        disable_web_page_preview: bool = False,
        reply_markup: InlineKeyboard | None = None,
    ) -> dict:
        """编辑消息文本"""
        if parse_mode is None:
            parse_mode = self.default_parse_mode

        data = {"text": text, "disable_web_page_preview": disable_web_page_preview}

        if isinstance(parse_mode, ParseMode):
            data["parse_mode"] = parse_mode.value
        elif parse_mode:
            data["parse_mode"] = parse_mode

        if chat_id is not None:
            data["chat_id"] = chat_id
        if message_id is not None:
            data["message_id"] = message_id
        if inline_message_id is not None:
            data["inline_message_id"] = inline_message_id
        if reply_markup:
            data["reply_markup"] = reply_markup.to_dict()

        return self._request("editMessageText", data)

    def delete_message(
        self,
        chat_id: int | str,
        message_id: int,
    ) -> bool:
        """删除消息"""
        return self._request("deleteMessage", {"chat_id": chat_id, "message_id": message_id})

    def copy_message(
        self,
        chat_id: int | str,
        from_chat_id: int | str,
        message_id: int,
        *,
        caption: str | None = None,
        parse_mode: ParseMode | str | None = None,
        disable_notification: bool = False,
        reply_to_message_id: int | None = None,
        reply_markup: InlineKeyboard | None = None,
        protect_content: bool = False,
    ) -> dict:
        """复制消息"""
        if parse_mode is None:
            parse_mode = self.default_parse_mode

        data = {
            "chat_id": chat_id,
            "from_chat_id": from_chat_id,
            "message_id": message_id,
            "disable_notification": disable_notification,
            "protect_content": protect_content,
        }

        if caption:
            data["caption"] = caption
        if isinstance(parse_mode, ParseMode):
            data["parse_mode"] = parse_mode.value
        elif parse_mode:
            data["parse_mode"] = parse_mode
        if reply_to_message_id:
            data["reply_to_message_id"] = reply_to_message_id
        if reply_markup:
            data["reply_markup"] = reply_markup.to_dict()

        return self._request("copyMessage", data)

    # ==================== 图片/文件 ====================

    def send_photo(
        self,
        chat_id: int | str,
        photo: str | Path | BinaryIO,
        *,
        caption: str | None = None,
        parse_mode: ParseMode | str | None = None,
        disable_notification: bool = False,
        reply_to_message_id: int | None = None,
        reply_markup: InlineKeyboard | None = None,
        protect_content: bool = False,
    ) -> dict:
        """
        发送图片

        Args:
            chat_id: 聊天 ID
            photo: 图片 URL、文件路径或文件对象
            caption: 图片说明
            parse_mode: 说明文本解析模式
            disable_notification: 静默发送
            reply_to_message_id: 回复消息 ID
            reply_markup: 键盘
            protect_content: 保护内容
        """
        if parse_mode is None:
            parse_mode = self.default_parse_mode

        data = {
            "chat_id": chat_id,
            "disable_notification": disable_notification,
            "protect_content": protect_content,
        }

        if caption:
            data["caption"] = caption
            if isinstance(parse_mode, ParseMode):
                data["parse_mode"] = parse_mode.value
            elif parse_mode:
                data["parse_mode"] = parse_mode

        if reply_to_message_id:
            data["reply_to_message_id"] = reply_to_message_id
        if reply_markup:
            data["reply_markup"] = reply_markup.to_dict()

        # 处理图片
        if isinstance(photo, str) and photo.startswith(("http://", "https://")):
            # URL
            data["photo"] = photo
            return self._request("sendPhoto", data)
        elif isinstance(photo, (str, Path)):
            # 文件路径
            path = Path(photo)
            with open(path, "rb") as f:
                content = f.read()
            files = {"photo": (path.name, content)}
            return self._request("sendPhoto", data, files=files, multipart=True)
        else:
            # 文件对象
            content = photo.read()
            filename = getattr(photo, "name", "photo.jpg")
            files = {"photo": (filename, content)}
            return self._request("sendPhoto", data, files=files, multipart=True)

    def send_document(
        self,
        chat_id: int | str,
        document: str | Path | BinaryIO,
        *,
        caption: str | None = None,
        parse_mode: ParseMode | str | None = None,
        disable_notification: bool = False,
        reply_to_message_id: int | None = None,
        reply_markup: InlineKeyboard | None = None,
        protect_content: bool = False,
        filename: str | None = None,
    ) -> dict:
        """发送文档"""
        if parse_mode is None:
            parse_mode = self.default_parse_mode

        data = {
            "chat_id": chat_id,
            "disable_notification": disable_notification,
            "protect_content": protect_content,
        }

        if caption:
            data["caption"] = caption
            if isinstance(parse_mode, ParseMode):
                data["parse_mode"] = parse_mode.value
            elif parse_mode:
                data["parse_mode"] = parse_mode

        if reply_to_message_id:
            data["reply_to_message_id"] = reply_to_message_id
        if reply_markup:
            data["reply_markup"] = reply_markup.to_dict()

        # 处理文档
        if isinstance(document, str) and document.startswith(("http://", "https://")):
            data["document"] = document
            return self._request("sendDocument", data)
        elif isinstance(document, (str, Path)):
            path = Path(document)
            with open(path, "rb") as f:
                content = f.read()
            fname = filename or path.name
            files = {"document": (fname, content)}
            return self._request("sendDocument", data, files=files, multipart=True)
        else:
            content = document.read()
            fname = filename or getattr(document, "name", "document.bin")
            files = {"document": (fname, content)}
            return self._request("sendDocument", data, files=files, multipart=True)

    # ==================== 聊天操作 ====================

    def send_chat_action(
        self,
        chat_id: int | str,
        action: str | ChatAction,
    ) -> bool:
        """
        发送聊天动作

        常用动作:
        - "typing" - 正在输入
        - "upload_photo" - 正在上传图片
        - "upload_document" - 正在上传文档
        - "find_location" - 正在查找位置
        """
        action_value = action if isinstance(action, str) else action
        return self._request("sendChatAction", {"chat_id": chat_id, "action": action_value})

    # ==================== 回调查询 ====================

    def answer_callback_query(
        self,
        callback_query_id: str,
        *,
        text: str | None = None,
        show_alert: bool = False,
        url: str | None = None,
        cache_time: int = 0,
    ) -> bool:
        """
        回答回调查询

        Args:
            callback_query_id: 回调 ID
            text: 通知文本
            show_alert: 显示为弹窗（而非 toast）
            url: 打开 URL
            cache_time: 缓存时间（秒）
        """
        data = {"callback_query_id": callback_query_id, "cache_time": cache_time}

        if text:
            data["text"] = text
            data["show_alert"] = show_alert
        if url:
            data["url"] = url

        return self._request("answerCallbackQuery", data)

    # ==================== 轮询 ====================

    def poll(
        self,
        handler: Callable[[Update], Any],
        *,
        offset: int | None = None,
        limit: int = 100,
        timeout: int = 30,
        allowed_updates: list[str] | None = None,
        running: Callable[[], bool] | None = None,
    ) -> None:
        """
        轮询处理更新

        Args:
            handler: 更新处理函数
            offset: 起始偏移量
            limit: 每次获取数量
            timeout: 长轮询超时
            allowed_updates: 允许的更新类型
            running: 返回 False 停止轮询
        """
        self._offset = offset or self._offset

        while running is None or running():
            try:
                updates_data = self.get_updates(
                    offset=self._offset,
                    limit=limit,
                    timeout=timeout,
                    allowed_updates=allowed_updates,
                )

                updates = [Update.from_dict(u) for u in updates_data]

                for update in updates:
                    self._offset = update.update_id + 1
                    try:
                        handler(update)
                    except Exception as e:
                        # 处理器异常不应中断轮询
                        print(f"Handler error: {e}")

            except TelegramTimeoutError:
                # 超时是正常的，继续轮询
                continue
            except TelegramError as e:
                print(f"Poll error: {e}")
                time.sleep(5)

    # ==================== 便捷方法 ====================

    def send_rss_entry(
        self,
        chat_id: int | str,
        title: str,
        link: str,
        summary: str = "",
        feed_title: str = "",
        *,
        show_preview: bool = True,
    ) -> dict:
        """
        发送 RSS 文章格式的消息

        格式:
        [Feed Title] Article Title
        https://example.com/article

        Summary text...
        """
        if feed_title:
            text = f"[{feed_title}] {title}\n{link}"
        else:
            text = f"{title}\n{link}"

        if summary:
            text += f"\n\n{summary}"

        return self.send_message(
            chat_id,
            text,
            disable_web_page_preview=not show_preview,
        )

    def send_article(
        self,
        chat_id: int | str,
        title: str,
        content: str,
        *,
        parse_mode: ParseMode | str = ParseMode.HTML,
        keyboard: InlineKeyboard | None = None,
    ) -> dict:
        """
        发送文章格式消息

        Args:
            chat_id: 聊天 ID
            title: 文章标题
            content: 文章内容
            parse_mode: 解析模式
            keyboard: 内联键盘
        """
        text = f"<b>{title}</b>\n\n{content}"
        return self.send_message(
            chat_id,
            text,
            parse_mode=parse_mode,
            reply_markup=keyboard,
            disable_web_page_preview=True,
        )
