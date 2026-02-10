# 开发指南

## 环境设置

```bash
# 克隆项目
git clone <repository-url>
cd rss_reader

# 创建虚拟环境
python -m venv venv
source venv/bin/activate  # Linux/macOS
# venv\Scripts\activate   # Windows

# 安装依赖
pip install -r requirements.txt
```

## 依赖

```
feedparser>=6.0.11    # RSS/Atom 解析（可选，推荐）
beautifulsoup4>=4.12.0  # 网页内容提取（用于 save 命令）
```

## 代码风格

- 使用 `from __future__ import annotations` 启用延迟类型注解
- 使用 `dataclass` 定义数据结构
- 类型注解使用 `str | Path` 而非 `Union[str, Path]`（Python 3.10+）

## 添加新的通知器

1. 在 `notifiers.py` 中实现 `Notifier` Protocol：

```python
@dataclass
class MyNotifier:
    config: str
    format_config: FormatConfig = FormatConfig()

    def send(self, entries: list[Entry]) -> int:
        count = 0
        for entry in entries:
            # 发送逻辑
            count += 1
        return count
```

2. 在 `notifier_config.py` 中添加配置解析：

```python
def add_notifier_args(parser: argparse.ArgumentParser) -> None:
    # 添加
    parser.add_argument("--my-notifier-config", default=None)

def notifier_from_args(args: argparse.Namespace):
    # 添加
    if kind == "my":
        return MyNotifier(config=args.my_notifier_config, ...)
```

## 扩展内容提取器

### 添加新的内容选择器

编辑 `content_extractor.py`：

```python
class ContentExtractor:
    CONTENT_SELECTORS: ClassVar[list[str]] = [
        "article",
        "main",
        ".your-custom-selector",  # 添加
    ]
```

### 自定义 Markdown 转换

覆盖 `_to_markdown` 方法或修改特定元素的转换逻辑。

## 测试

```bash
# 测试少量订阅
python -m rss_reader pipeline --limit-feeds 2 --per-feed 3

# 测试内容提取
python -m rss_reader save --limit-feeds 1 --per-feed 1 --force-extract
```

## 调试

### 查看原始 RSS

```python
from rss_reader.fetcher import fetch_url

result = fetch_url("https://example.com/rss")
print(result.content.decode())
```

### 查看解析结果

```python
from rss_reader.parser import parse_feed
from rss_reader.fetcher import fetch_url

fetched = fetch_url("https://example.com/rss")
entries = parse_feed(fetched.content, "https://example.com/rss", "Example")
for entry in entries:
    print(entry.title, entry.link)
```

### 测试内容提取

```python
from rss_reader.content_extractor import ContentExtractor

extractor = ContentExtractor()
content = extractor.extract("https://example.com/article")
print(content.content)  # Markdown 格式
```

## 发布

```bash
# 更新版本号
# vim rss_reader/__init__.py

# 构建
python -m build

# 上传到 PyPI
python -m twine upload dist/*
```

## 常见问题

### Q: 如何处理特殊字符的文件名？

`MarkdownWriter._sanitize_filename()` 会自动处理：
- 移除 `< > : " / \ | ? *`
- 替换空格为下划线
- 限制长度为 100 字符

### Q: 如何处理抓取反爬虫？

`fetcher.py` 中设置了 User-Agent，可以在配置中修改：

```python
DEFAULT_UA = "rss_reader/0.1 (+https://example.local)"
```

### Q: 如何实现增量更新？

使用 `SeenStore` 记录已处理的文章 ID：

```python
store = SeenStore(".state/seen.json")
store.load()

if store.is_new(entry.entry_id):
    # 处理新文章

store.save()
```
