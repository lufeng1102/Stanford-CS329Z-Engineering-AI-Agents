"""语料：把一个目录下的 Markdown 读成 Document。

这一层是「非参数记忆」的入口 —— RAG 论文里那个可替换的文本索引，
换索引就能换世界，工程上就是换这个 scan 的 root。

10/5 官网 HW1 的邮件档案放出后，在这里加一个 .jsonl 分支即可，
下游（切块 / 向量化 / 检索 / 生成）一行都不用动。
"""

from __future__ import annotations

import hashlib
from dataclasses import dataclass
from pathlib import Path

# 别把练习自己索引进索引：目录里除了语料还有 assignments/
DEFAULT_EXCLUDE_DIRS = frozenset({"assignments", "index", "__pycache__", ".git"})
DEFAULT_SUFFIXES = (".md",)


@dataclass(frozen=True)
class Document:
    path: str  # 相对仓库根，例：podcasts/courses/核心/CS329Z/readings/notes/w2-rag.md
    text: str


def repo_root(start: Path) -> Path:
    """向上找到含 CLAUDE.md 的那一层，当仓库根。找不到就退回 start。"""
    for candidate in (start, *start.parents):
        if (candidate / "CLAUDE.md").exists():
            return candidate
    return start


def scan(
    root: Path,
    *,
    suffixes: tuple[str, ...] = DEFAULT_SUFFIXES,
    exclude_dirs: frozenset[str] = DEFAULT_EXCLUDE_DIRS,
    base: Path | None = None,
) -> tuple[list[Document], str]:
    """递归读 root 下的 Markdown，返回 (documents, 指纹)。

    指纹吃的是「相对路径 + mtime + 字节数」。语料变了指纹就变，
    索引据此决定重建 —— 对应「文档表示离线算」那一半：
    算出一次就落盘，线上只编码 query。
    """
    root = root.resolve()
    base = (base or repo_root(root)).resolve()

    files: list[Path] = []
    for path in sorted(root.rglob("*")):
        if not path.is_file() or path.suffix not in suffixes:
            continue
        if any(part in exclude_dirs for part in path.relative_to(root).parts):
            continue
        files.append(path)

    documents: list[Document] = []
    digest = hashlib.sha256()
    for path in files:
        text = path.read_text(encoding="utf-8", errors="replace")
        try:
            rel = str(path.relative_to(base))
        except ValueError:  # 不在仓库内（--corpus 指到别处）
            rel = str(path)
        documents.append(Document(path=rel, text=text))
        stat = path.stat()
        digest.update(f"{rel}\t{stat.st_mtime_ns}\t{stat.st_size}\n".encode("utf-8"))

    return documents, digest.hexdigest()
