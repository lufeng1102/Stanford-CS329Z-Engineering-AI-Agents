"""切块：Document → Chunk，保留原文与行号。

课表把这讲拆成「embedding / vector store / **chunking** / hybrid search / cross-encoder」，
chunking 是单列的一项。这里只做最保守的一种：

  空行切段 → 贪心打包到预算 → 相邻块之间回退几行做重叠

两条硬约束：
  1. **不改写原文。** chunk.text 永远是原文的一段（连 Markdown 标记一起留着，
     表格和代码块因此不会被切碎），所以 start_line/end_line 一定指得回原文。
  2. **允许重叠。** 一句话被切在两块中间时，至少有一块能完整看到它。

RAG 论文的 chunk 是「约 100 词的 Wikipedia 段落」；这里是同一个动作的中文版。
"""

from __future__ import annotations

from corpus import Document
from store import Chunk

TARGET_CHARS = 900  # 一块的目标字数（中文一个字=一个字符）
OVERLAP_CHARS = 150  # 相邻块的重叠预算
MIN_CHARS = 80  # 小于这个的碎块直接丢掉


def _width(lines: list[str], start: int, end: int) -> int:
    """lines[start:end] 的字符宽度。"""
    return sum(len(line) + 1 for line in lines[start:end])


def _find_blocks(lines: list[str], target_chars: int) -> list[tuple[int, int]]:
    """切段：空行分段。单段自己就超预算时（长表格 / 长代码块）按行硬切。"""
    blocks: list[tuple[int, int]] = []
    i, n = 0, len(lines)
    while i < n:
        if not lines[i].strip():
            i += 1
            continue
        j = i
        while j < n and lines[j].strip():
            j += 1
        if _width(lines, i, j) <= target_chars:
            blocks.append((i, j))
        else:
            k = i
            while k < j:
                end, width = k, 0
                while end < j and (width == 0 or width + len(lines[end]) + 1 <= target_chars):
                    width += len(lines[end]) + 1
                    end += 1
                blocks.append((k, end))
                k = end
        i = j
    return blocks


def _pack(
    lines: list[str], blocks: list[tuple[int, int]], target_chars: int, overlap_chars: int
) -> list[tuple[int, int]]:
    """把段打包成块。返回的是行区间 [start, end)（0-based，半开）。"""
    spans: list[tuple[int, int]] = []
    i = 0
    while i < len(blocks):
        start, width, end = i, 0, i
        while end < len(blocks):
            w = _width(lines, *blocks[end])
            if width and width + w > target_chars:
                break
            width += w
            end += 1
        spans.append((blocks[start][0], blocks[end - 1][1]))
        if end >= len(blocks):
            break
        # 重叠：从块尾往回退，直到攒够 overlap_chars。
        # back 恒 >= start + 1，所以每轮一定前进，不会死循环。
        back, overlap = end, 0
        while back - 1 > start and overlap < overlap_chars:
            back -= 1
            overlap += _width(lines, *blocks[back])
        i = back
    return spans


def chunk_document(
    document: Document,
    *,
    target_chars: int = TARGET_CHARS,
    overlap_chars: int = OVERLAP_CHARS,
    min_chars: int = MIN_CHARS,
    first_id: int = 0,
) -> list[Chunk]:
    lines = document.text.splitlines()
    if not lines:
        return []
    spans = _pack(lines, _find_blocks(lines, target_chars), target_chars, overlap_chars)
    if len(spans) >= 2 and _width(lines, *spans[-1]) < min_chars:
        spans[-2] = (spans[-2][0], spans[-1][1])  # 尾巴太碎，并回上一块
        spans.pop()

    chunks: list[Chunk] = []
    for start, end in spans:
        text = "\n".join(lines[start:end]).strip()
        if len(text) < min_chars:
            continue
        chunks.append(
            Chunk(
                chunk_id=first_id + len(chunks),
                path=document.path,
                start_line=start + 1,  # 转成 1-based 闭区间
                end_line=end,
                text=text,
            )
        )
    return chunks


def chunk_documents(documents: list[Document], **kwargs) -> list[Chunk]:
    chunks: list[Chunk] = []
    for document in documents:
        chunks.extend(chunk_document(document, first_id=len(chunks), **kwargs))
    return chunks
