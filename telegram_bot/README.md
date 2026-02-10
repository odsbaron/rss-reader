# Telegram Bot API Wrapper

一个轻量级、功能完整的 Telegram Bot API Python 封装库。

## 特性

- **完整 API 支持**：消息发送、编辑、删除，图片/文档发送
- **内联键盘**：支持 URL 按钮和回调按钮
- **回复键盘**：自定义回复键盘
- **回调查询处理**：处理按钮点击
- **长轮询 & Webhook**：两种接收更新模式
- **RSS 格式化**：内置 RSS 文章推送格式化器
- **异常处理**：完整的异常类型和错误处理
- **类型注解**：完整的类型提示

## 安装

```bash
pip install -r requirements.txt
```

## 快速开始

### 1. 创建 Bot

向 [@BotFather](https://t.me/BotFather) 发送 `/newbot` 创建机器人，获取 Token。

### 2. 发送消息

```python
from telegram_bot import TelegramBot, ParseMode

bot = TelegramBot("YOUR_BOT_TOKEN")

# 发送文本消息
bot.send_message(
    chat_id=123456789,
    text="Hello, World!",
    parse_mode=ParseMode.HTML,
)
```

### 3. 轮询模式

```python
from telegram_bot import TelegramBot
from telegram_bot.types import Update

bot = TelegramBot("YOUR_BOT_TOKEN")

def handle_update(update: Update):
    if update.message:
        chat_id = update.message.chat.id
        text = update.message.text
        bot.send_message(chat_id, f"你说: {text}")

bot.poll(handle_update)
```

### 4. 发送图片

```python
# 从 URL
bot.send_photo(chat_id, "https://example.com/image.jpg")

# 从文件
bot.send_photo(chat_id, "/path/to/image.jpg")

# 从文件对象
with open("image.jpg", "rb") as f:
    bot.send_photo(chat_id, f)
```

### 5. 内联键盘

```python
from telegram_bot.types import InlineKeyboard, InlineKeyboardButton

keyboard = (
    InlineKeyboard()
    .add_row(
        InlineKeyboardButton("按钮 1", callback_data="btn1"),
        InlineKeyboardButton("按钮 2", callback_data="btn2"),
    )
    .add_row(
        InlineKeyboardButton("打开 Google", url="https://google.com"),
    )
)

bot.send_message(
    chat_id,
    "请选择:",
    reply_markup=keyboard,
)
```

### 6. 处理回调

```python
def handle_update(update: Update):
    if update.callback_query:
        query = update.callback_query
        if query.data == "btn1":
            bot.answer_callback_query(query.id, "点击了按钮 1!")
            bot.edit_message_text(
                chat_id=query.message.chat.id,
                message_id=query.message.message_id,
                text="你选择了按钮 1",
            )
```

### 7. RSS 文章推送

```python
from telegram_bot.formatter import RSSFormatter

formatter = RSSFormatter(
    include_feed=True,
    include_published=True,
    summary_max_chars=200,
)

article = {
    "title": "文章标题",
    "link": "https://example.com/article",
    "summary": "文章摘要...",
    "feed_title": "技术博客",
    "published": "2024-01-15",
}

text = formatter.format(article)
bot.send_message(chat_id, text, parse_mode=ParseMode.HTML)
```

## API 参考

### TelegramBot

| 方法 | 说明 |
|------|------|
| `send_message()` | 发送文本消息 |
| `edit_message_text()` | 编辑消息 |
| `delete_message()` | 删除消息 |
| `copy_message()` | 复制消息 |
| `send_photo()` | 发送图片 |
| `send_document()` | 发送文档 |
| `send_chat_action()` | 发送聊天动作 |
| `answer_callback_query()` | 回答回调查询 |
| `get_updates()` | 获取更新（轮询） |
| `set_webhook()` | 设置 Webhook |
| `poll()` | 开始轮询 |
| `send_rss_entry()` | 发送 RSS 文章 |

### 消息选项

```python
bot.send_message(
    chat_id,
    "消息内容",
    parse_mode=ParseMode.HTML,           # 解析模式
    disable_web_page_preview=True,       # 禁用链接预览
    disable_notification=False,          # 静默发送
    reply_to_message_id=123,             # 回复消息
    protect_content=False,               # 禁止转发
)
```

### 解析模式

- `ParseMode.MARKDOWN` - Markdown 格式
- `ParseMode.MARKDOWN_V2` - Markdown V2 格式
- `ParseMode.HTML` - HTML 格式
- `ParseMode.NONE` - 无格式

### 异常类型

| 异常 | 说明 |
|------|------|
| `TelegramError` | 基础异常 |
| `TelegramAPIError` | API 错误 |
| `TelegramNetworkError` | 网络错误 |
| `TelegramTimeoutError` | 超时 |
| `TelegramRateLimitError` | 速率限制 (429) |
| `TelegramUnauthorizedError` | 未授权 (401) |
| `TelegramForbiddenError` | 权限不足 (403) |

## 示例

查看 `examples/` 目录获取完整示例：

- `echo_bot.py` - 简单的 Echo Bot
- `rss_notifier.py` - RSS 文章推送
- `webhook_bot.py` - Webhook 模式

## Webhook 设置

### 使用 ngrok 测试

```bash
# 安装 ngrok
brew install ngrok

# 启动隧道
ngrok http 8443
```

然后设置 Webhook：

```python
bot.set_webhook("https://your-id.ngrok.io/webhook")
```

### 生产环境

需要配置 HTTPS：

```python
from flask import Flask

app = Flask(__name__)

# 使用 SSL 证书
app.run(
    host="0.0.0.0",
    port=8443,
    ssl_context=("cert.pem", "key.pem"),
)
```

## 注意事项

1. **长轮询** 适合开发和测试
2. **Webhook** 适合生产环境（需要 HTTPS）
3. Bot Token 需要保密，不要提交到代码仓库
4. 消息大小限制：文本 4096 字符，标题 1024 字符
5. 速率限制：同一聊天每秒最多 30 条消息
