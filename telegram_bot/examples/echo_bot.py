"""
简单的 Echo Bot 示例

运行:
    export TELEGRAM_BOT_TOKEN="your_bot_token"
    python echo_bot.py
"""

import os

from telegram_bot import TelegramBot, ParseMode
from telegram_bot.types import Update, InlineKeyboard, InlineKeyboardButton


def main():
    token = os.getenv("TELEGRAM_BOT_TOKEN")
    if not token:
        print("请设置 TELEGRAM_BOT_TOKEN 环境变量")
        return

    bot = TelegramBot(token, default_parse_mode=ParseMode.HTML)

    # 获取 bot 信息
    me = bot.get_me()
    print(f"启动 Bot: @{me.get('username')}")

    # 定义更新处理器
    def handle_update(update: Update):
        if update.message:
            chat_id = update.message.chat.id
            text = update.message.text or ""

            print(f"收到消息: {text}")

            if text == "/start":
                bot.send_message(
                    chat_id,
                    "<b>欢迎使用!</b>\n\n我是一个简单的 Echo Bot。\n发送任何消息，我会回复你。",
                )
            elif text == "/help":
                bot.send_message(
                    chat_id,
                    "<b>可用命令:</b>\n"
                    "/start - 开始\n"
                    "/help - 帮助\n"
                    "/keyboard - 测试键盘\n"
                    "/photo - 发送图片测试",
                )
            elif text == "/keyboard":
                # 带键盘的消息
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
                    "请选择一个按钮:",
                    reply_markup=keyboard,
                )
            elif text == "/photo":
                # 发送图片（使用 URL）
                bot.send_photo(
                    chat_id,
                    "https://picsum.photos/400/300",
                    caption="这是一张随机图片",
                )
            else:
                # 回复消息
                bot.send_message(
                    chat_id,
                    f"你说: <i>{text}</i>",
                )

        elif update.callback_query:
            # 处理回调查询
            query = update.callback_query
            data = query.data or ""

            print(f"收到回调: {data}")

            # 答复回调
            if data == "btn1":
                bot.answer_callback_query(query.id, "你点击了按钮 1!", show_alert=True)
                bot.edit_message_text(
                    chat_id=query.message.chat.id,
                    message_id=query.message.message_id,
                    text="你选择了 <b>按钮 1</b>",
                )
            elif data == "btn2":
                bot.answer_callback_query(query.id, "你点击了按钮 2!")
                bot.edit_message_text(
                    chat_id=query.message.chat.id,
                    message_id=query.message.message_id,
                    text="你选择了 <b>按钮 2</b>",
                )

    print("Bot 正在运行... 按 Ctrl+C 停止")

    # 开始轮询
    bot.poll(
        handle_update,
        timeout=30,
    )


if __name__ == "__main__":
    main()
