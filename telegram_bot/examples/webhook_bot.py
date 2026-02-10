"""
Webhook Bot 示例

使用 Flask/FastAPI 设置 Webhook 接收更新
"""

import os
from functools import lru_cache

# 这里需要安装 Flask 或 FastAPI
# pip install flask

try:
    from flask import Flask, request, jsonify

    HAS_FLASK = True
except ImportError:
    HAS_FLASK = False

from telegram_bot import TelegramBot, ParseMode
from telegram_bot.types import Update, InlineKeyboard


class WebhookBot:
    """基于 Webhook 的 Bot"""

    def __init__(self, token: str, webhook_url: str):
        self.bot = TelegramBot(token, default_parse_mode=ParseMode.HTML)
        self.webhook_url = webhook_url
        self.app = Flask(__name__) if HAS_FLASK else None

        if self.app:
            self._setup_routes()

    def _setup_routes(self):
        """设置路由"""

        @self.app.route("/webhook", methods=["POST"])
        def webhook():
            """处理 Webhook 请求"""
            if request.is_json:
                data = request.get_json()
                update = Update.from_dict(data)
                self.handle_update(update)
                return jsonify({"ok": True})
            return jsonify({"ok": False, "error": "not json"}), 400

        @self.app.route("/health", methods=["GET"])
        def health():
            """健康检查"""
            return jsonify({"status": "ok"})

    def handle_update(self, update: Update):
        """处理更新"""
        if update.message:
            chat_id = update.message.chat.id
            text = update.message.text or ""

            print(f"收到消息: {text}")

            if text == "/start":
                self.bot.send_message(
                    chat_id,
                    "<b>欢迎!</b>\n\n这是基于 Webhook 的 Bot。",
                )
            else:
                self.bot.send_message(chat_id, f"你说: {text}")

        elif update.callback_query:
            query = update.callback_query
            self.bot.answer_callback_query(query.id, "已收到!")

    def set_webhook(self):
        """设置 Webhook"""
        result = self.bot.set_webhook(self.webhook_url)
        print(f"Webhook 设置结果: {result}")

    def delete_webhook(self):
        """删除 Webhook"""
        result = self.bot.delete_webhook()
        print(f"Webhook 删除结果: {result}")

    def run(self, host: str = "0.0.0.0", port: int = 8443, **kwargs):
        """运行服务器"""
        if not self.app:
            raise RuntimeError("Flask 未安装")

        self.set_webhook()
        print(f"启动 Webhook 服务器: {host}:{port}")
        self.app.run(host=host, port=port, **kwargs)


def main():
    if not HAS_FLASK:
        print("请先安装 Flask: pip install flask")
        return

    token = os.getenv("TELEGRAM_BOT_TOKEN")
    if not token:
        print("请设置 TELEGRAM_BOT_TOKEN 环境变量")
        return

    # Webhook URL (需要 HTTPS)
    webhook_url = os.getenv(
        "WEBHOOK_URL", "https://your-domain.com/webhook"
    )

    bot = WebhookBot(token, webhook_url)

    # 先删除旧的 webhook（如果有的话）
    # bot.delete_webhook()

    # 设置新的 webhook 并启动服务器
    bot.run(port=8443, ssl_context=("cert.pem", "key.pem"))


if __name__ == "__main__":
    main()
