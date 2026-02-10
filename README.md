# RSS Reader Framework

一个轻量级、模块化的 RSS/Atom 阅读器，支持多通道推送和文章内容持久化。

## 特性

- **RSS/Atom 解析**：支持 RSS 0.91/0.92/1.0/2.0 和 Atom 1.0 格式
- **OPML 订阅管理**：批量导入订阅源
- **多通道推送**：控制台、Webhook、Telegram、邮件
- **内容持久化**：自动提取网页正文并保存为 Markdown
- **状态管理**：去重处理，避免重复推送

## 安装

```bash
# 克隆项目
git clone <repository-url>
cd rss_reader

# 安装依赖
pip install -r requirements.txt
```

## 快速开始

### 读取并推送到控制台

```bash
python -m rss_reader pipeline --opml test_rss.opml --notifier stdout
```

默认状态文件：
- `.state/seen.json` - 已读文章 ID
- `.state/outbox.json` - 新文章队列
- `.state/sent.json` - 已发送文章 ID

### 保存文章为 Markdown

```bash
python -m rss_reader save --opml test_rss.opml --output-dir articles
```

输出结构：
```
articles/
├── Simon_Willison's_Weblog/
│   └── 2026-02-09_Article_Title.md
└── Jeff_Geerling/
    └── 2026-02-07_Another_Article.md
```

## 命令

### pipeline - 读取并推送

```bash
python -m rss_reader pipeline [options]
```

| 选项 | 默认值 | 说明 |
|------|--------|------|
| `--opml` | `test_rss.opml` | OPML 订阅文件 |
| `--notifier` | `stdout` | 通知类型 |
| `--per-feed` | `20` | 每订阅最多文章数 |
| `--limit-feeds` | `None` | 限制订阅数量 |
| `--timeout` | `15.0` | HTTP 超时（秒） |

### save - 保存为 Markdown

```bash
python -m rss_reader save [options]
```

| 选项 | 默认值 | 说明 |
|------|--------|------|
| `--opml` | `feeds.opml` | OPML 订阅文件 |
| `--output-dir` | `articles` | 输出目录 |
| `--force-extract` | `False` | 强制从网页提取 |
| `--min-length` | `500` | RSS 摘要长度阈值 |

### push - 推送已有文章

```bash
python -m rss_reader push --notifier stdout
```

## 推送配置

### Webhook

```bash
python -m rss_reader pipeline \
  --notifier webhook \
  --webhook-url https://example.com/webhook \
  --webhook-token $TOKEN
```

### Telegram

```bash
python -m rss_reader pipeline \
  --notifier telegram \
  --telegram-token $TELEGRAM_TOKEN \
  --telegram-chat-id $CHAT_ID
```

### 邮件

```bash
python -m rss_reader pipeline \
  --notifier smtp \
  --smtp-host smtp.gmail.com \
  --smtp-port 587 \
  --smtp-user $EMAIL \
  --smtp-password $PASS \
  --smtp-from $EMAIL \
  --smtp-to $TO_EMAIL
```

## 格式化选项

```bash
# 包含发布时间
python -m rss_reader pipeline --include-published

# 限制摘要长度
python -m rss_reader pipeline --summary-max-chars 120

# 自定义模板
python -m rss_reader pipeline \
  --format-template "[{feed}] {title}\n{link}\n{summary}"
```

## 定时任务

使用 cron 定时执行（每 30 分钟）：

```bash
*/30 * * * * cd /path/to/rss_reader && python -m rss_reader pipeline --notifier telegram --telegram-token $TOKEN --telegram-chat-id $CHAT_ID
```

## 文档

详细文档请查看 [docs/](docs/) 目录：

- [项目结构](docs/ARCHITECTURE.md)
- [核心模块详解](docs/MODULES.md)
- [命令行使用指南](docs/COMMANDS.md)
- [开发指南](docs/DEVELOPMENT.md)

## 依赖

```
feedparser>=6.0.11     # RSS/Atom 解析（可选，推荐）
beautifulsoup4>=4.12.0 # 网页内容提取（用于 save 命令）
```

## 许可

MIT License
