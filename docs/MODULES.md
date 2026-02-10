# 核心模块详解

## 数据结构

### Entry

```python
@dataclass(frozen=True)
class Entry:
    entry_id: str      # 文章唯一标识
    title: str        # 标题
    link: str         # 文章链接
    published: str    # 发布时间
    summary: str      # RSS 摘要
    feed_title: str   # 订阅源标题
    feed_url: str     # 订阅源 URL
    content: str      # 完整内容（可选）
```

### FeedConfig

```python
@dataclass(frozen=True)
class FeedConfig:
    title: str      # 订阅源名称
    xml_url: str    # RSS/Atom URL
    html_url: str   # 网站主页 URL
```

## 模块说明

### fetcher.py - HTTP 请求

```python
def fetch_url(url: str, timeout: float = 15.0) -> FetchResult
```

- 设置自定义 User-Agent
- 统一的超时处理
- 返回 `FetchResult(url, content, content_type)`

### parser.py - RSS/Atom 解析

```python
def parse_feed(content: bytes, feed_url: str, fallback_title: str) -> list[Entry]
```

支持格式：
- RSS 0.91/0.92/1.0/2.0
- Atom 1.0

解析优先级：
1. 优先使用 `feedparser`（如果可用）
2. 降级到内置 XML 解析器

内容字段优先级：
- RSS: `description` → `content:encoded`
- Atom: `summary` → `content`

### opml.py - 订阅管理

```python
def load_opml(path: str | Path) -> list[FeedConfig]
```

解析 OPML 文件，提取 `<outline xmlUrl="...">` 元素。

### reader.py - 读取聚合

```python
def read_feeds(
    opml_path: str | Path,
    state_path: str | Path,
    *,
    per_feed: int = 20,
    limit_feeds: int | None = None,
    timeout: float = 15.0,
) -> ReadResult
```

功能：
1. 加载 OPML 订阅列表
2. 并发读取所有 feeds
3. 过滤已读文章
4. 返回 `ReadResult(entries, errors)`

### store.py - 状态存储

```python
class IdStore:
    def load() -> None           # 从 JSON 加载
    def save() -> None           # 保存到 JSON
    def is_new(id: str) -> bool  # 检查并标记为新
    def has(id: str) -> bool     # 检查是否存在
    def add(id: str) -> None     # 添加 ID
```

存储格式：
```json
["entry_id_1", "entry_id_2", ...]
```

### outbox.py - 文章队列

```python
def write_outbox(entries: Iterable[Entry], errors: Iterable[str], path: str | Path) -> None
def load_outbox(path: str | Path) -> tuple[list[Entry], list[str]]
```

格式：
```json
{
  "entries": [...],
  "errors": [...]
}
```

### push.py - 推送逻辑

```python
def push_entries(
    entries: Iterable[Entry],
    notifier: Notifier,
    sent_state: str | Path,
    *,
    limit: int | None = None,
) -> PushResult
```

功能：
1. 过滤已发送的文章
2. 调用通知器发送
3. 更新已发送状态

### notifiers.py - 通知器

#### StdoutNotifier

```python
@dataclass
class StdoutNotifier:
    format_config: FormatConfig = FormatConfig()
```

输出到控制台，每篇文章后打印 `---` 分隔符。

#### WebhookNotifier

```python
@dataclass
class WebhookNotifier:
    url: str
    token: str | None = None
    timeout: float = 10.0
    include_text: bool = False
```

发送 POST 请求：
- Headers: `Authorization: Bearer {token}`
- Body: JSON 包含 `entries` 和可选的 `messages`

#### TelegramNotifier

```python
@dataclass
class TelegramNotifier:
    bot_token: str
    chat_id: str
    timeout: float = 10.0
```

调用 Telegram Bot API：
```
POST https://api.telegram.org/bot{token}/sendMessage
```

#### EmailNotifier

```python
@dataclass
class EmailNotifier:
    host: str
    port: int
    from_addr: str
    to_addr: str
    username: str | None = None
    password: str | None = None
    use_tls: bool = True
```

发送 SMTP 邮件，支持 TLS 和认证。

### content_extractor.py - 内容提取

```python
class ContentExtractor:
    def extract(self, url: str) -> ExtractedContent

class MarkdownWriter:
    def write(self, entry: Entry, content: ExtractedContent) -> Path
```

功能：
1. 下载网页
2. 使用 BeautifulSoup 提取正文
3. 转换为 Markdown
4. 保存到文件（按订阅源分目录）

内容选择器优先级：
```python
CONTENT_SELECTORS = [
    "article",
    "[role='main']",
    "main",
    ".post", ".entry", ".article",
    ".post-content", ".entry-content", ".article-content",
    "#content", "#main", "#post",
]
```

噪音元素过滤：
```python
SKIP_SELECTORS = [
    "nav", "footer", "header", "aside",
    ".sidebar", ".comments", ".related", ".share",
    "script", "style", "noscript", "iframe",
]
```
