"""
RSS 文章推送示例

演示如何使用 Telegram Bot 推送 RSS 文章
"""

import os
from pathlib import Path

from telegram_bot import TelegramBot, ParseMode
from telegram_bot.formatter import RSSFormatter
from telegram_bot.types import InlineKeyboard, InlineKeyboardButton


# 示例 RSS 文章
SAMPLE_ARTICLE = {
    "title": "Python 3.12 发布：新特性一览",
    "link": "https://example.com/python-3-12",
    "summary": "Python 3.12 带来了许多新特性，包括更好的错误消息、性能改进、新的 f-string 调试语法等。本文将详细介绍这些变化...",
    "feed_title": "技术博客",
    "published": "2024-01-15 10:30:00",
    "entry_id": "12345",
}


def send_simple_article(bot: TelegramBot, chat_id: int | str):
    """发送简单文章"""
    bot.send_message(
        chat_id,
        "<b>Python 3.12 发布</b>\n\n"
        "Python 3.12 带来了许多新特性！",
        parse_mode=ParseMode.HTML,
    )


def send_article_with_link(bot: TelegramBot, chat_id: int | str):
    """发送带链接的文章"""
    bot.send_message(
        chat_id,
        '<a href="https://example.com/article"><b>点击阅读完整文章</b></a>',
        parse_mode=ParseMode.HTML,
        disable_web_page_preview=False,
    )


def send_rss_entry(bot: TelegramBot, chat_id: int | str, entry: dict):
    """使用内置 RSS 格式化器"""
    bot.send_rss_entry(
        chat_id,
        title=entry["title"],
        link=entry["link"],
        summary=entry["summary"],
        feed_title=entry["feed_title"],
        show_preview=False,
    )


def send_formatted_rss(bot: TelegramBot, chat_id: int | str, entry: dict):
    """使用自定义格式化器"""
    formatter = RSSFormatter(
        include_feed=True,
        include_published=True,
        summary_max_chars=200,
        use_html=True,
    )

    text = formatter.format(entry)

    bot.send_message(
        chat_id,
        text,
        parse_mode=ParseMode.HTML,
        disable_web_page_preview=True,
    )


def send_article_with_keyboard(bot: TelegramBot, chat_id: int | str):
    """发送带按钮的文章"""
    keyboard = (
        InlineKeyboard()
        .add_row(
            InlineKeyboardButton("📖 阅读全文", url="https://example.com/article"),
            InlineKeyboardButton("🔖 收藏", callback_data="save"),
        )
        .add_row(
            InlineKeyboardButton("🗑 删除", callback_data="delete"),
        )
    )

    bot.send_message(
        chat_id,
        "<b>推荐文章</b>\n\n这是一篇关于 Python 新特性的文章...",
        parse_mode=ParseMode.HTML,
        reply_markup=keyboard,
    )


def send_article_with_photo(bot: TelegramBot, chat_id: int | str, photo_path: str):
    """发送带图片的文章"""
    keyboard = InlineKeyboard().add_row(
        InlineKeyboardButton("查看更多", url="https://example.com")
    )

    bot.send_photo(
        chat_id,
        photo_path,
        caption="<b>精彩图片</b>\n\n这是一张配图",
        parse_mode=ParseMode.HTML,
        reply_markup=keyboard,
    )


def send_long_article(bot: TelegramBot, chat_id: int | str):
    """发送长文章（分多段）"""
    article_content = """
<b>Python 3.12 新特性详解</b>

本文将详细介绍 Python 3.12 的新特性：

<i>1. 更好的错误消息</i>
现在 Python 会提供更有帮助的错误提示...

<i>2. f-string 调试</i>
可以使用 f"{var=}" 语法快速调试...

<i>3. 性能改进</i>
CPython 解释器性能提升 15%...
    """.strip()

    bot.send_message(
        chat_id,
        article_content,
        parse_mode=ParseMode.HTML,
        disable_web_page_preview=True,
    )


def main():
    token = os.getenv("TELEGRAM_BOT_TOKEN")
    if not token:
        print("请设置 TELEGRAM_BOT_TOKEN 环境变量")
        return

    chat_id = os.getenv("TELEGRAM_CHAT_ID")
    if not chat_id:
        print("请设置 TELEGRAM_CHAT_ID 环境变量")
        return

    bot = TelegramBot(token, default_parse_mode=ParseMode.HTML)

    print("发送测试消息...")

    # 发送各种格式的消息
    send_simple_article(bot, chat_id)
    send_rss_entry(bot, chat_id, SAMPLE_ARTICLE)
    send_formatted_rss(bot, chat_id, SAMPLE_ARTICLE)
    send_article_with_keyboard(bot, chat_id)
    send_long_article(bot, chat_id)

    # 如果有图片文件
    # photo_path = "path/to/image.jpg"
    # send_article_with_photo(bot, chat_id, photo_path)

    print("发送完成!")


if __name__ == "__main__":
    main()
