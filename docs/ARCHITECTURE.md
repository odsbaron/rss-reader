# 项目结构

```
rss_reader/
├── rss_reader/
│   ├── __init__.py           # 模块初始化
│   ├── __main__.py           # 命令行入口点（子命令分发）
│   │
│   ├── 核心模块
│   ├── fetcher.py            # HTTP 请求
│   ├── parser.py             # RSS/Atom 解析
│   ├── opml.py               # OPML 订阅文件解析
│   ├── reader.py             # 读取聚合逻辑
│   │
│   ├── 状态管理
│   ├── store.py              # ID 存储（已读/已发送）
│   ├── outbox.py             # 待处理文章队列
│   │
│   ├── 推送系统
│   ├── push.py               # 推送逻辑
│   ├── notifiers.py          # 通知器实现
│   ├── notifier_config.py    # 通知器配置管理
│   ├── push_cli.py           # 推送 CLI
│   │
│   ├── 内容处理
│   ├── content_extractor.py  # 网页内容提取 + Markdown 转换
│   ├── save_cli.py           # 保存文章 CLI
│   │
│   ├── CLI 入口
│   ├── cli.py                # 基础读取 CLI
│   └── pipeline.py           # 读取+推送一体化流程
│
├── docs/                     # 文档目录
│   ├── README.md             # 文档索引
│   ├── ARCHITECTURE.md       # 本文件
│   ├── MODULES.md            # 核心模块详解
│   ├── COMMANDS.md           # 命令行使用指南
│   └── DEVELOPMENT.md        # 开发指南
│
├── test_rss.opml             # 示例订阅文件（86个技术博客）
├── requirements.txt          # Python 依赖
└── README.md                 # 项目说明
```

## 运行时目录

```
.state/                      # 状态目录（自动创建）
├── seen.json                # 已阅读文章 ID
├── sent.json                # 已发送文章 ID
└── outbox.json              # 新文章队列

articles/                    # 文章保存目录
├── Simon_Willison's_Weblog/
│   ├── 2026-02-09_Article_Title.md
│   └── ...
└── Jeff_Geerling/
    └── ...
```

## 设计原则

### 1. 模块化设计

每个功能独立成模块，职责单一：

| 模块 | 职责 |
|------|------|
| `fetcher` | HTTP 请求，User-Agent 设置 |
| `parser` | RSS/Atom 解析，Entry 数据结构 |
| `reader` | 聚合多个 feeds，过滤新文章 |
| `store` | JSON 持久化，去重逻辑 |
| `push` | 推送调度 |
| `notifiers` | 各种通知通道实现 |

### 2. Protocol 接口

使用 `Protocol` 定义通知器接口：

```python
class Notifier(Protocol):
    def send(self, entries: list[Entry]) -> int:
        ...
```

任何实现此接口的类都可作为通知器使用。

### 3. 降级处理

- `feedparser` 不可用时自动切换到内置 XML 解析器
- RSS 摘要过短时自动下载网页提取正文

### 4. 数据流

```
OPML 文件
    ↓
[FeedConfig 列表]
    ↓
[fetcher] → HTTP 请求
    ↓
[parser] → Entry 列表
    ↓
[reader] → 过滤新文章
    ↓
[outbox] ← 持久化
    ↓
[push] → [notifier] → 推送
    ↓
[sent store] ← 记录已发送
```
