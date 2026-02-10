# RSS Reader 文档

一个轻量级、模块化的 RSS/Atom 阅读器，支持多通道推送和文章内容持久化。

## 特性

- **RSS/Atom 解析**：支持 RSS 0.91/0.92/1.0/2.0 和 Atom 1.0 格式
- **OPML 订阅管理**：批量导入订阅源
- **多通道推送**：控制台、Webhook、Telegram、邮件
- **内容持久化**：自动提取网页正文并保存为 Markdown
- **状态管理**：去重处理，避免重复推送

## 快速开始

```bash
# 安装依赖
pip install -r requirements.txt

# 读取订阅并推送到控制台
python -m rss_reader pipeline --opml test_rss.opml --notifier stdout

# 保存文章为 Markdown
python -m rss_reader save --opml test_rss.opml --output-dir articles
```

## 目录

- [项目结构](#项目结构)
- [核心模块](#核心模块)
- [命令行使用](#命令行使用)
- [配置说明](#配置说明)
- [开发指南](#开发指南)
