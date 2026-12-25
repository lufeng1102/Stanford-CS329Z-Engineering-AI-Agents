"""融合：把两路检索结果合并成一路。课表把 hybrid search 单列一项，这一层就是那一项。

**位置很关键 —— 它架在 `retrieve.search()` 之上，不是塞进 `embed.py` 里。**

tfidf 和 dense 的向量住在两个不同的空间里：一个 10870 维稀疏词表、一个 512 维稠密
（`--inspect` 报的就是这两个数）。`Vector = dict[int, float]`（`store.py`）装得下一路，
装不下两路。硬合成一个 `Embedder`，就得让 `embed.py` 知道自己被融合 —— README 那句
「换档只换 `embed.py`」的红利立刻没了。

所以两路各自用**同一个** `search()` 打分（k 传 pool），这里只管合并。
`embed.py` / `store.py` / `retrieve.py` 一行不用改。

两种合并方式，对应讲义菜单里的两条路：

    rrf     排名融合。只看名次不看分，所以不用归一化，两路量纲可以完全不同。
            代价是丢掉「赢多少」—— 第 1 名领先第 2 名多少它不关心。
    score   分数融合。各自 min-max 归一化到 [0,1] 再按权重相加。保留了「赢多少」，
            但归一化是池子内的相对量，pool 一变分数就变。

共同点：**两路都先各自多召回（pool），再合并。** 各取 top-k 再合，等于把候选池
砍到 2k，融合本来能救回来的块根本进不来 —— README 那条 letta 就在第 49 名上。
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Mapping, Sequence

from retrieve import Hit
from store import Chunk, Index

DEFAULT_RRF_K = 60  # 原论文（Cormack et al. 2009）用的值，也是 README 里试过的那个

# 一路的检索结果：档位名 + 按分数降序的池子
Arm = tuple[str, Sequence[Hit]]


@dataclass(frozen=True)
class Vote:
    """某一路给某个块投的票。"""

    tier: str
    rank: int  # 1-based，在**这一路的池子里**排第几
    score: float  # 这一路的原始分（余弦），不是融合分


@dataclass(frozen=True)
class FusedHit:
    """融合后的一条。

    `score` 是**融合分**：量纲随融合方式变（RRF 分是 1/(k+rank) 的和，score 分是
    加权归一化值），不要当余弦读，也别跨查询比大小。
    `votes` 是证据：这个块被哪几路捞到、各排第几 —— 融合把谁捞上来了、
    又是谁的票把它拽下去了，全在这一行里。
    """

    score: float
    chunk: Chunk
    votes: tuple[Vote, ...]


def _take(fused: list[FusedHit], k: int) -> list[FusedHit]:
    """按分数降序切前 k。同分用 chunk_id 兜底，保证同输入出同结果。"""
    if k <= 0:
        return []
    fused.sort(key=lambda hit: (-hit.score, hit.chunk.chunk_id))
    return fused[:k]


def _collect(arms: Sequence[Arm]) -> tuple[dict[int, Chunk], dict[int, list[Vote]]]:
    """把两路的池子摊成 chunk_id → (块, 票)。两路都用 chunk_id 认块。

    前提是两路索引同源（`assert_aligned` 守这条）—— 于是「同一个块的
    tfidf 分」和「同一个块的 dense 分」靠 id 天然配得上，不用做任何对齐。
    """
    chunks: dict[int, Chunk] = {}
    votes: dict[int, list[Vote]] = {}
    for tier, hits in arms:
        for rank, hit in enumerate(hits, start=1):
            chunk_id = hit.chunk.chunk_id
            chunks.setdefault(chunk_id, hit.chunk)
            votes.setdefault(chunk_id, []).append(
                Vote(tier=tier, rank=rank, score=hit.score)
            )
    return chunks, votes


def rrf(arms: Sequence[Arm], k: int, *, rrf_k: int = DEFAULT_RRF_K) -> list[FusedHit]:
    """排名融合：`score(d) = Σ_路 1 / (rrf_k + rank_路(d))`。

    名次从 1 起。某一路没有这个块 → **那一路不投票**（记 0），而不是记一个
    「很差的分数」。这正是 RRF 能容忍单路召回的原因：只被一路捞到的块也进得来。

    `rrf_k` 是平滑项：它压住「第 1 名相对第 2 名」的优势。
    调小 → 更信各路头部；调大 → 两路投的票更平等（第 49 名的票也更值钱）。
    """
    chunks, votes = _collect(arms)
    fused = [
        FusedHit(
            score=sum(1.0 / (rrf_k + vote.rank) for vote in arm_votes),
            chunk=chunks[chunk_id],
            votes=tuple(arm_votes),
        )
        for chunk_id, arm_votes in votes.items()
    ]
    return _take(fused, k)


def score_fusion(
    arms: Sequence[Arm], k: int, *, weights: Mapping[str, float] | None = None
) -> list[FusedHit]:
    """分数融合：每路先在自己池子里 min-max 归一化，再按权重相加。

    **为什么要归一化**：tfidf 余弦和 dense 余弦的分布不一样 —— 一个是稀疏词表的
    点积，值域的尺度跟稠密余弦没有可比性。直接相加等于让量纲大的那路说了算。

    **归一化是池子内的相对量**：同一个块换个 pool，分数就变。所以融合分只在
    同一次查询内可比，跨查询别比大小。

    `weights` 按档位名给权重（不必和为 1，只有比值有意义）；不给则等权。
    **某路池子里分数全相等（max == min）→ 该路归一化全 0，等于弃权** ——
    这比「全记 1.0」诚实：分数没有任何区分度时，它对排序不提供信息。
    """
    weights = dict(weights) if weights else {tier: 1.0 for tier, _ in arms}
    chunks, votes = _collect(arms)
    totals: dict[int, float] = {}

    for tier, hits in arms:
        if not hits:
            continue
        scores = [hit.score for hit in hits]
        low, span = min(scores), max(scores) - min(scores)
        weight = weights.get(tier, 0.0)
        for hit in hits:
            chunk_id = hit.chunk.chunk_id
            normalized = (hit.score - low) / span if span > 0 else 0.0
            totals[chunk_id] = totals.get(chunk_id, 0.0) + weight * normalized

    fused = [
        FusedHit(score=totals[chunk_id], chunk=chunk, votes=tuple(votes[chunk_id]))
        for chunk_id, chunk in chunks.items()
    ]
    return _take(fused, k)


FUSION_METHODS = {"rrf": rrf, "score": score_fusion}


def assert_aligned(indexes: Sequence[Index]) -> None:
    """两路索引必须出自**同一份切块** —— chunk_id 序列逐条相同。

    融合靠 chunk_id 把「同一个块的两路分数」配起来。两路要是错位了，融合不会
    报错，只会把 A 块的 tfidf 分和 B 块的 dense 分加到一起，然后安静地给出一个
    看起来完全正常的错结果。所以在这里硬拦，别让它有机会安静。
    """
    if len(indexes) < 2:
        return
    reference = [chunk.chunk_id for chunk in indexes[0].chunks]
    for position, other in enumerate(indexes[1:], start=2):
        current = [chunk.chunk_id for chunk in other.chunks]
        if current == reference:
            continue
        where = next(
            (i for i, (a, b) in enumerate(zip(reference, current)) if a != b),
            min(len(reference), len(current)),
        )
        raise ValueError(
            f"第 {position} 路索引与第 1 路错位：{len(reference)} 块 vs {len(current)} 块，"
            f"从第 {where + 1} 块起对不上。两路必须由同一份 chunks 产出 —— "
            f"先删掉 index/ 重跑一次 --rebuild。"
        )
