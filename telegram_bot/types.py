"""Telegram Bot API 类型定义"""

from dataclasses import dataclass, field
from enum import Enum
from typing import Any


class ParseMode(Enum):
    """消息解析模式"""

    MARKDOWN = "Markdown"
    MARKDOWN_V2 = "MarkdownV2"
    HTML = "HTML"
    NONE = None


@dataclass
class Chat:
    """聊天对象"""

    id: int
    type: str  # "private", "group", "supergroup", "channel"
    title: str | None = None
    username: str | None = None
    first_name: str | None = None
    last_name: str | None = None


@dataclass
class User:
    """用户对象"""

    id: int
    is_bot: bool
    first_name: str
    last_name: str | None = None
    username: str | None = None
    language_code: str | None = None


@dataclass
class MessageEntity:
    """消息实体（如链接、提及等）"""

    type: str
    offset: int
    length: int
    url: str | None = None


@dataclass
class PhotoSize:
    """照片尺寸"""

    file_id: str
    file_unique_id: str
    width: int
    height: int
    file_size: int | None = None


@dataclass
class Document:
    """文档"""

    file_id: str
    file_unique_id: str
    file_name: str | None = None
    mime_type: str | None = None
    file_size: int | None = None


@dataclass
class CallbackQuery:
    """回调查询"""

    id: str
    from_user: User
    message: "Message | None"
    data: str | None = None
    chat_instance: str = ""


@dataclass
class InlineKeyboardButton:
    """内联键盘按钮"""

    text: str
    url: str | None = None
    callback_data: str | None = None
    web_app: dict[str, Any] | None = None

    def to_dict(self) -> dict:
        result: dict[str, Any] = {"text": self.text}
        if self.url:
            result["url"] = self.url
        if self.callback_data:
            result["callback_data"] = self.callback_data
        if self.web_app:
            result["web_app"] = self.web_app
        return result


@dataclass
class InlineKeyboard:
    """内联键盘"""

    rows: list[list[InlineKeyboardButton]] = field(default_factory=list)

    def add_row(self, *buttons: InlineKeyboardButton) -> "InlineKeyboard":
        """添加一行按钮"""
        self.rows.append(list(buttons))
        return self

    def add_button(self, button: InlineKeyboardButton) -> "InlineKeyboard":
        """添加一个按钮到当前行（如果没有行则创建新行）"""
        if not self.rows:
            self.rows.append([])
        self.rows[-1].append(button)
        return self

    def to_dict(self) -> list[list[dict]]:
        """转换为 API 格式"""
        return [[btn.to_dict() for btn in row] for row in self.rows]

    @classmethod
    def from_url(cls, text: str, url: str) -> "InlineKeyboard":
        """创建一个 URL 按钮键盘"""
        return cls().add_row(InlineKeyboardButton(text=text, url=url))

    @classmethod
    def from_callback(cls, text: str, data: str) -> "InlineKeyboard":
        """创建一个回调按钮键盘"""
        return cls().add_row(InlineKeyboardButton(text=text, callback_data=data))


@dataclass
class ReplyKeyboardButton:
    """回复键盘按钮"""

    text: str
    request_contact: bool = False
    request_location: bool = False
    request_poll: dict[str, Any] | None = None

    def to_dict(self) -> dict:
        result: dict[str, Any] = {"text": self.text}
        if self.request_contact:
            result["request_contact"] = True
        if self.request_location:
            result["request_location"] = True
        if self.request_poll:
            result["request_poll"] = self.request_poll
        return result


@dataclass
class ReplyKeyboard:
    """回复键盘"""

    rows: list[list[ReplyKeyboardButton]] = field(default_factory=list)
    resize: bool = True
    one_time: bool = False
    selective: bool = False

    def add_row(self, *buttons: ReplyKeyboardButton | str) -> "ReplyKeyboard":
        """添加一行按钮"""
        row = []
        for btn in buttons:
            if isinstance(btn, str):
                btn = ReplyKeyboardButton(text=btn)
            row.append(btn)
        self.rows.append(row)
        return self

    def add_button(self, button: ReplyKeyboardButton | str) -> "ReplyKeyboard":
        """添加一个按钮"""
        if not self.rows:
            self.rows.append([])
        if isinstance(button, str):
            button = ReplyKeyboardButton(text=button)
        self.rows[-1].append(button)
        return self

    def to_dict(self) -> dict:
        return {
            "keyboard": [[btn.to_dict() for btn in row] for row in self.rows],
            "resize_keyboard": self.resize,
            "one_time_keyboard": self.one_time,
            "selective": self.selective,
        }


@dataclass
class ReplyKeyboardRemove:
    """移除回复键盘"""

    remove_keyboard: bool = True
    selective: bool = False

    def to_dict(self) -> dict:
        return {
            "remove_keyboard": self.remove_keyboard,
            "selective": self.selective,
        }


@dataclass
class Message:
    """消息对象"""

    message_id: int
    date: int
    chat: Chat
    from_user: User | None = None
    text: str | None = None
    entities: list[MessageEntity] | None = None
    photo: list[PhotoSize] | None = None
    document: Document | None = None
    reply_to_message: "Message | None" = None
    edit_date: int | None = None

    @classmethod
    def from_dict(cls, data: dict) -> "Message":
        """从 API 响应创建"""
        chat = Chat(**data.get("chat", {}))
        from_data = data.get("from")
        from_user = User(**from_data) if from_data else None

        photo = None
        if data.get("photo"):
            photo = [PhotoSize(**p) for p in data["photo"]]

        document = None
        if data.get("document"):
            document = Document(**data["document"])

        entities = None
        if data.get("entities"):
            entities = [MessageEntity(**e) for e in data["entities"]]

        return cls(
            message_id=data["message_id"],
            date=data["date"],
            chat=chat,
            from_user=from_user,
            text=data.get("text"),
            entities=entities,
            photo=photo,
            document=document,
            edit_date=data.get("edit_date"),
        )


@dataclass
class Update:
    """更新对象"""

    update_id: int
    message: Message | None = None
    edited_message: Message | None = None
    callback_query: CallbackQuery | None = None
    channel_post: Message | None = None
    edited_channel_post: Message | None = None

    @classmethod
    def from_dict(cls, data: dict) -> "Update":
        """从 API 响应创建"""
        msg_data = data.get("message")
        message = Message.from_dict(msg_data) if msg_data else None

        edited_data = data.get("edited_message")
        edited_message = Message.from_dict(edited_data) if edited_data else None

        channel_data = data.get("channel_post")
        channel_post = Message.from_dict(channel_data) if channel_data else None

        edited_channel_data = data.get("edited_channel_post")
        edited_channel_post = (
            Message.from_dict(edited_channel_data) if edited_channel_data else None
        )

        callback_data = data.get("callback_query")
        callback_query = None
        if callback_data:
            from_user = User(**callback_data.get("from", {}))
            msg = callback_data.get("message")
            callback_query = CallbackQuery(
                id=callback_data["id"],
                from_user=from_user,
                message=Message.from_dict(msg) if msg else None,
                data=callback_data.get("data"),
                chat_instance=callback_data.get("chat_instance", ""),
            )

        return cls(
            update_id=data["update_id"],
            message=message,
            edited_message=edited_message,
            callback_query=callback_query,
            channel_post=channel_post,
            edited_channel_post=edited_channel_post,
        )


@dataclass
class SendOptions:
    """发送消息选项"""

    parse_mode: ParseMode | str | None = None
    disable_web_page_preview: bool = False
    disable_notification: bool = False
    reply_to_message_id: int | None = None
    reply_markup: InlineKeyboard | ReplyKeyboard | ReplyKeyboardRemove | None = None
    protect_content: bool = False
    allow_sending_without_reply: bool = False
    message_thread_id: int | None = None

    def to_dict(self) -> dict:
        """转换为 API 参数"""
        result: dict[str, Any] = {}

        if isinstance(self.parse_mode, ParseMode):
            result["parse_mode"] = self.parse_mode.value
        elif self.parse_mode:
            result["parse_mode"] = self.parse_mode

        if self.disable_web_page_preview:
            result["disable_web_page_preview"] = True
        if self.disable_notification:
            result["disable_notification"] = True
        if self.reply_to_message_id:
            result["reply_to_message_id"] = self.reply_to_message_id
        if self.protect_content:
            result["protect_content"] = True
        if self.allow_sending_without_reply:
            result["allow_sending_without_reply"] = True
        if self.message_thread_id:
            result["message_thread_id"] = self.message_thread_id

        if self.reply_markup:
            result["reply_markup"] = self.reply_markup.to_dict()

        return result


@dataclass
class ChatAction:
    """聊天动作"""

    TYPING = "typing"
    RECORD_VIDEO = "record_video"
    RECORD_VIDEO_NOTE = "record_video_note"
    RECORD_VOICE = "record_voice"
    UPLOAD_PHOTO = "upload_photo"
    UPLOAD_VIDEO = "upload_video"
    UPLOAD_VIDEO_NOTE = "upload_video_note"
    UPLOAD_VOICE = "upload_voice"
    UPLOAD_DOCUMENT = "upload_document"
    FIND_LOCATION = "find_location"
    RECORD_VIDEO_NOTE = "record_video_note"
    CHOOSE_STICKER = "choose_sticker"
