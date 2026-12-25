"""检索打分：query 向量 × 库里每个 chunk 向量，取余弦最高的前 k 个。

上面四层（语料 / 切块 / 向量化 / 向量库）都是离线的一次性工作，`rag.py --inspect` 可自证。
这一层是**线上**每次查询都要跑的：扫全库打分 → 按分数降序 → 切前 k。
"""

from __future__ import annotations

from dataclasses import dataclass

from embed import dot
from store import Chunk, Index, Vector


@dataclass(frozen=True)
class Hit:
    score: float
    chunk: Chunk


def search(query_vector: Vector, index: Index, k: int) -> list[Hit]:
    """返回按 score 降序的 top-k。

    这就是 RAG 论文里的 `p(z|x) ∝ exp(d(z)ᵀq(x))` **那一项**：
    不作 softmax、不边缘化、不训 retriever、K 固定。
    指数是单调的，排序时加不加 `exp` 结果一样，所以连 `exp` 都不用算。

    `score` = 余弦相似度 = 两个向量的点积 —— 两边在编码时都已 L2 归一化
    （`embed.l2_normalize`），所以这里不用再除模长。

    `dot(a, b)` 只遍历 a 的非零维，所以 **query 必须放第一个参数**：
    query 只有 5~6 个非零维，chunk 有几十到几百维，写反了要多算一个量级。

    库里不足 k 条时，切片自动返回现有的全部，不补空。
    """
    # chunks 和 vectors 是平行列表，靠位置对齐 —— Index.__init__ 保证等长。
    # 用 zip 把「同一块的两种表示」配起来，省掉一个容易错位的手写下标。
    hits = [
        Hit(score=dot(query_vector, vector), chunk=chunk)
        for chunk, vector in zip(index.chunks, index.vectors)
    ]
    hits.sort(key=lambda hit: hit.score, reverse=True)
    return hits[:k]

