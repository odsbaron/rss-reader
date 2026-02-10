# 命令行使用指南

## 子命令

```bash
python -m rss_reader <command> [options]
```

可用命令：
- `pipeline` - 读取并推送（默认）
- `save` - 保存文章为 Markdown
- `push` - 从 outbox 推送已有文章

## pipeline 命令

读取 RSS feeds 并推送到通知通道。

```bash
python -m rss_reader pipeline [options]
```

### 选项

| 选项 | 默认值 | 说明 |
|------|--------|------|
| `--opml` | `test_rss.opml` | OPML 订阅文件路径 |
| `--seen` | `.state/seen.json` | 已读文章状态文件 |
| `--outbox` | `.state/outbox.json` | 新文章输出文件 |
| `--sent` | `.state/sent.json` | 已发送文章状态文件 |
| `--per-feed` | `20` | 每个订阅最多读取文章数 |
| `--limit-feeds` | `None` | 限制处理的订阅数量 |
| `--timeout` | `15.0` | HTTP 超时（秒） |
| `--push-limit` | `None` | 最多推送文章数 |

### 通知器选项

| 选项 | 说明 |
|------|------|
| `--notifier` | 通知类型: `stdout`, `webhook`, `telegram`, `smtp` |
| `--webhook-url` | Webhook URL |
| `--webhook-token` | Bearer Token |
| `--webhook-include-text` | 包含格式化文本 |
| `--telegram-token` | Telegram Bot Token |
| `--telegram-chat-id` | Telegram Chat ID |
| `--smtp-host` | SMTP 主机 |
| `--smtp-port` | SMTP 端口 |
| `--smtp-user` | SMTP 用户名 |
| `--smtp-password` | SMTP 密码 |
| `--smtp-from` | 发件人地址 |
| `--smtp-to` | 收件人地址 |
| `--smtp-no-tls` | 禁用 TLS |

### 格式化选项

| 选项 | 说明 |
|------|------|
| `--format-template` | 自定义模板 `{feed} {title} {link} {published} {summary}` |
| `--summary-max-chars` | 摘要最大字符数（默认 280） |
| `--no-summary` | 排除摘要 |
| `--include-published` | 包含发布时间 |
| `--no-feed` | 排除订阅源名称 |

### 示例

```bash
# 推送到控制台
python -m rss_reader pipeline --notifier stdout --include-published

# 推送到 Telegram
python -m rss_reader pipeline \
  --notifier telegram \
  --telegram-token $TOKEN \
  --telegram-chat-id $CHAT_ID

# 推送到 Webhook
python -m rss_reader pipeline \
  --notifier webhook \
  --webhook-url https://example.com/webhook \
  --webhook-token $TOKEN

# 发送邮件
python -m rss_reader pipeline \
  --notifier smtp \
  --smtp-host smtp.gmail.com \
  --smtp-port 587 \
  --smtp-user $EMAIL \
  --smtp-password $PASS \
  --smtp-from $EMAIL \
  --smtp-to $TO_EMAIL
```

## save 命令

提取文章内容并保存为 Markdown。

```bash
python -m rss_reader save [options]
```

### 选项

| 选项 | 默认值 | 说明 |
|------|--------|------|
| `--opml` | `feeds.opml` | OPML 订阅文件 |
| `--output-dir` | `articles` | 输出目录 |
| `--limit-feeds` | `None` | 限制订阅数量 |
| `--per-feed` | `20` | 每订阅最多文章数 |
| `--timeout` | `30.0` | HTTP 超时（秒） |
| `--min-length` | `500` | RSS 摘要长度阈值 |
| `--force-extract` | `False` | 强制从网页提取 |

### 示例

```bash
# 保存所有文章
python -m rss_reader save --opml test_rss.opml

# 测试：只处理 3 个订阅，每订阅 2 篇
python -m rss_reader save \
  --opml test_rss.opml \
  --limit-feeds 3 \
  --per-feed 2

# 强制从网页提取（忽略 RSS 内容）
python -m rss_reader save --force-extract
```

## push 命令

从 outbox 推送已保存的文章。

```bash
python -m rss_reader push [options]
```

继承 pipeline 的所有通知器和格式化选项。

### 示例

```bash
# 推送 outbox 中的文章到 Telegram
python -m rss_reader push \
  --notifier telegram \
  --telegram-token $TOKEN \
  --telegram-chat-id $CHAT_ID
```

## 环境变量

配置也可以通过环境变量传递：

| 变量 | 对应选项 |
|------|----------|
| `WEBHOOK_URL` | `--webhook-url` |
| `WEBHOOK_TOKEN` | `--webhook-token` |
| `TELEGRAM_TOKEN` | `--telegram-token` |
| `TELEGRAM_CHAT_ID` | `--telegram-chat-id` |
| `SMTP_HOST` | `--smtp-host` |
| `SMTP_PORT` | `--smtp-port` |
| `SMTP_USER` | `--smtp-user` |
| `SMTP_PASSWORD` | `--smtp-password` |
| `SMTP_FROM` | `--smtp-from` |
| `SMTP_TO` | `--smtp-to` |
