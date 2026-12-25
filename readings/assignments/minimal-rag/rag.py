#!/usr/bin/env python3
"""最小 RAG：embedding → 检索 → 生成。不用框架，只用 chat completion。

    python3 rag.py --inspect                                  # 自证脚手架：语料/切块/向量
    python3 rag.py "哪篇笔记讲了 ColBERT 的 MaxSim" -k 3        # 跑一条查询
    python3 rag.py "..." --tier dense                         # 换档，检索代码一份不动
    python3 rag.py "..." --rebuild                            # 语料变了 / 想重算
    python3 rag.py "..." --show-prompt                        # 看拼给生成器的东西
    python3 rag.py "..." --live                               # 需要 ANTHROPIC_API_KEY
    python3 rag.py --gold                                     # 黄金问答 hit@k

默认 mock，不联网、不烧 token（沿用 Week 2 那层 `llm.py` 的约定）。
"""

from __future__ import annotations

import argparse
import contextlib
import io
import json
import sys
from dataclasses import dataclass
from pathlib import Path

from chunk import chunk_documents
from corpus import Document, scan
from embed import Embedder, configure_queries, load_embedder, make_embedder
from fuse import (
    DEFAULT_RRF_K,
    FUSION_METHODS,
    FusedHit,
    Vote,
    assert_aligned,
    rrf,
    score_fusion,
)
from generate import SYSTEM, build_prompt
from llm_bridge import add_live_flag, banner, bind_llm
from retrieve import Hit, search
from store import Chunk, Index, Vector

HERE = Path(__file__).resolve().parent
COURSE = HERE.parents[2]  # 核心/CS329Z（往上三层：minimal-rag → assignments → readings）
DEFAULT_CORPUS = COURSE
INDEX_ROOT = HERE / "index"
GOLD_PATH = HERE / "gold.json"
PREVIEW_CHARS = 220


HYBRID_TIERS = ("tfidf", "dense")  # hybrid 就是这两路；顺序固定，--alpha 认第一个


@dataclass(frozen=True)
class LoadedArm:
    """一路：档位名 + 索引 + 编码器。单档一条，hybrid 两条。"""

    tier: str
    index: Index
    embedder: Embedder
    reused: bool


@dataclass(frozen=True)
class FusionOptions:
    """融合的开关。单档时只有 pool 用得上，其余是 hybrid 的事。"""

    method: str = "rrf"
    pool: int = 50
    rrf_k: int = DEFAULT_RRF_K
    alpha: float = 0.5

    @property
    def label(self) -> str:
        """给输出用的一行自描述 —— 对照表里得看得出来这是哪一行。"""
        return f"{self.method}·pool={self.pool}"


def resolve_arms(
    corpus_dir: Path, tier: str, rebuild: bool
) -> tuple[list[LoadedArm], list[Document], str]:
    """把 `--tier` 解析成「臂」的列表：单档一条，hybrid 两条。

    每臂**各自**按指纹复用/重建，所以 `index/tfidf` 和 `index/dense` 是两份独立
    缓存 —— 切一次档不会把两边的索引都推翻。两臂真要重建时共用同一份 chunks，
    于是 chunk_id 天然逐条对齐（`assert_aligned` 再兜一道）。

    这就是两篇论文的共同点：**文档表示离线算、线上只编码 query。**
    """
    documents, fingerprint = scan(corpus_dir)
    names = HYBRID_TIERS if tier == "hybrid" else (tier,)
    chunks: list[Chunk] | None = None  # 惰性切一次；两臂共用它
    arms: list[LoadedArm] = []

    for name in names:
        index_dir = INDEX_ROOT / name
        meta = Index.read_meta(index_dir)
        fresh = (
            not rebuild
            and meta is not None
            and meta.get("fingerprint") == fingerprint
            and meta.get("tier") == name
        )
        if fresh:
            arms.append(
                LoadedArm(name, Index.load(index_dir), load_embedder(meta["embedder"]), True)
            )
            continue

        if chunks is None:
            chunks = chunk_documents(documents)
        texts = [chunk.text for chunk in chunks]
        embedder = make_embedder(name)
        embedder.fit(texts)
        index = Index(chunks, embedder.encode(texts))
        index.save(index_dir, fingerprint=fingerprint, tier=name, embedder_state=embedder.state())
        arms.append(LoadedArm(name, index, embedder, False))

    if len(arms) > 1:
        assert_aligned([arm.index for arm in arms])  # 错位的话融合会安静地算错
    return arms, documents, fingerprint


def retrieve(
    question: str,
    arms: list[LoadedArm],
    k: int,
    options: FusionOptions,
    instruction: bool | None,
) -> list[FusedHit]:
    """每臂编码 query → `search(pool)` → 一臂直通，多臂走融合。

    在线只编码 query，而且每臂只编一次 —— 文档那边是离线算好的。

    **空的 query 向量不许投票。** 问句切不出 token（或切出来的全是 OOV）时，
    这一路给每个块打的分都是 0，排序退化成「按入库顺序」—— 而它**照样投出一张
    「第 1 名」的票**，在 RRF 里和真票等值。`python3 rag.py "..."` 就是这么坏的：
    输出看起来完全正常，其实一半是入库顺序。所以在这里把没信号的臂摘掉。
    """
    live: list[tuple[LoadedArm, Vector]] = []
    muted: list[str] = []
    for arm in arms:
        embedder = configure_queries(arm.embedder, instruction)
        vector = embedder.encode_queries([question])[0]
        if any(vector.values()):  # 空向量 / 全 0 → 这一路对每个块打的分都一样
            live.append((arm, vector))
        else:
            muted.append(arm.tier)

    if muted:
        print(
            f"[检索] 摘掉没信号的一路：{'、'.join(muted)} —— 问句 {question!r} "
            "切不出 token（没有拉丁词、也没有汉字），query 向量是空的，"
            "这一路给每个块打的分都一样。",
            file=sys.stderr,
        )
    if not live:
        raise SystemExit(
            f"这个问句切不出任何 token：{question!r}。"
            "空向量的「检索结果」只是入库顺序，与其给一份看起来正常的错答案，不如停在这里。"
        )

    # 单臂没必要多召回，pool 就是 k；多臂才要把池子放大 —— 各取 top-k 再合，
    # 等于把候选池砍到 2k，融合本来能救回来的块根本进不来。
    depth = options.pool if len(live) > 1 else k
    arm_hits: list[tuple[str, list[Hit]]] = [
        (arm.tier, search(vector, arm.index, depth)) for arm, vector in live
    ]

    if len(arm_hits) == 1:
        # 单臂也包成 FusedHit：票行就是它自己的名次。形状和 hybrid 一致，便于并排看。
        tier, hits = arm_hits[0]
        return [
            FusedHit(score=hit.score, chunk=hit.chunk, votes=(Vote(tier, rank, hit.score),))
            for rank, hit in enumerate(hits, start=1)
        ][:k]

    method = FUSION_METHODS[options.method]
    if options.method == "rrf":
        return method(arm_hits, k, rrf_k=options.rrf_k)
    # alpha 是 arm_hits[0]（tfidf）的权重，另一路拿剩下的
    return method(
        arm_hits, k, weights={arm_hits[0][0]: options.alpha, arm_hits[1][0]: 1.0 - options.alpha}
    )


def preview(text: str, limit: int = PREVIEW_CHARS) -> str:
    flat = " ".join(text.split())
    return flat if len(flat) <= limit else flat[:limit] + " …"


def show_hits(hits: list[FusedHit]) -> None:
    for rank, hit in enumerate(hits, start=1):
        print(f"\n[{rank}]  {hit.score:.4f}  {hit.chunk.cite}")
        if hit.votes:
            # 票行是融合的账本：哪几路捞到了它、各排第几。单档时就是它自己的名次。
            print(f"     {'  '.join(f'{v.tier}#{v.rank}' for v in hit.votes)}")
        print(f"     {preview(hit.chunk.text)}")


def cmd_selftest() -> int:
    """融合层的机制自证：不碰 gold、不加载模型、不联网、不用语料。

    断言的是 fuse.py 的**代数** —— 票投得对不对、两路有没有错位；
    不是它的**收益**。融合这轮到底该不该上，看 `--gold` 的四方对照表。
    """

    def chunk(cid: int) -> Chunk:
        return Chunk(
            chunk_id=cid,
            path=f"synthetic/doc{cid}.md",
            start_line=1,
            end_line=2,
            text=f"块 {cid}",
        )

    def arm(tier: str, ranked: list[tuple[int, float]]) -> tuple[str, list[Hit]]:
        """ranked 按分数降序给 (chunk_id, score)：名次 = 列表下标 + 1。"""
        return tier, [Hit(score=score, chunk=chunk(cid)) for cid, score in ranked]

    results: list[tuple[str, bool, str]] = []

    def check(name: str, ok: bool, detail: str = "") -> None:
        results.append((name, ok, detail))

    banner("融合自证")

    # ---- 排名融合 RRF ----
    # tfidf 池：1 排 #1、2 排 #2、3 排 #3；dense 池：9 排 #1、8 排 #2、3 排 #3。
    # 于是 3 在两路都是第 3，1 只在 tfidf 排第 1 —— 这两条正是 RRF 的分水岭。
    tfidf = arm("tfidf", [(1, 0.90), (2, 0.50), (3, 0.30)])
    dense = arm("dense", [(9, 0.95), (8, 0.60), (3, 0.40)])
    ranked = rrf([tfidf, dense], 10)
    by_id = {hit.chunk.chunk_id: hit for hit in ranked}

    check(
        "RRF 两路共识 > 单路力挺：chunk3（两路#3）赢 chunk1（tfidf#1）",
        by_id[3].score > by_id[1].score,
        f"chunk3={by_id[3].score:.5f} vs chunk1={by_id[1].score:.5f}",
    )
    check(
        "RRF 分值 = Σ 1/(rrf_k + 名次)",
        abs(by_id[3].score - 2 / 63) < 1e-12 and abs(by_id[1].score - 1 / 61) < 1e-12,
        f"chunk3={by_id[3].score:.5f} 期望 {2 / 63:.5f}；chunk1={by_id[1].score:.5f} 期望 {1 / 61:.5f}",
    )
    check(
        "RRF 票数 = 该块出现的路数（缺席的那路不投票）",
        len(by_id[3].votes) == 2 and len(by_id[1].votes) == 1,
        f"chunk3 拿到 {len(by_id[3].votes)} 票，chunk1 拿到 {len(by_id[1].votes)} 票",
    )
    check(
        "RRF 结果 ⊆ 两路池子的并集，不补空",
        {hit.chunk.chunk_id for hit in ranked} == {1, 2, 3, 8, 9},
        f"拿到 {len(ranked)} 条：{sorted(hit.chunk.chunk_id for hit in ranked)}",
    )
    check(
        "RRF 尊重 k：池子比 k 大时只切前 k",
        len(rrf([tfidf, dense], 2)) == 2,
        f"k=2 拿到 {len(rrf([tfidf, dense], 2))} 条",
    )

    # ---- 分数融合 ----
    # tfidf 池 1/2/3 → min-max 归一化 1.0 / 0.5 / 0.0
    # dense 池 2/3/1 → min-max 归一化 1.0 / 0.5 / 0.0
    tfidf = arm("tfidf", [(1, 0.90), (2, 0.50), (3, 0.10)])
    dense = arm("dense", [(2, 0.80), (3, 0.60), (1, 0.40)])
    ranked = score_fusion([tfidf, dense], 10, weights={"tfidf": 0.5, "dense": 0.5})
    by_id = {hit.chunk.chunk_id: hit for hit in ranked}

    check(
        "分数融合 = 各路先 min-max 归一化，再按权重相加",
        abs(by_id[2].score - 0.75) < 1e-12
        and abs(by_id[1].score - 0.50) < 1e-12
        and abs(by_id[3].score - 0.25) < 1e-12,
        f"chunk2={by_id[2].score:.4f}（期望 0.75） "
        f"chunk1={by_id[1].score:.4f}（0.50） chunk3={by_id[3].score:.4f}（0.25）",
    )
    check(
        "分数融合也认共识：两路都靠前的 chunk2 赢只在一路排第一的 chunk1",
        by_id[2].score > by_id[1].score,
        f"chunk2={by_id[2].score:.4f} vs chunk1={by_id[1].score:.4f}",
    )

    ranked = score_fusion([tfidf, dense], 10, weights={"tfidf": 1.0, "dense": 0.0})
    check(
        "权重的意义：tfidf 权重拉满 → 退化成 tfidf 单路的排序",
        [hit.chunk.chunk_id for hit in ranked] == [1, 2, 3],
        f"排序 {[hit.chunk.chunk_id for hit in ranked]}，期望 [1, 2, 3]",
    )

    flat = arm("dense", [(7, 0.50), (6, 0.50)])
    ranked = score_fusion(
        [arm("tfidf", [(1, 0.90), (2, 0.40)]), flat], 10, weights={"tfidf": 0.5, "dense": 0.5}
    )
    by_id = {hit.chunk.chunk_id: hit for hit in ranked}
    check(
        "某路分数全相等（max == min）→ 该路归一化全 0，等于弃权",
        abs(by_id[1].score - 0.50) < 1e-12 and abs(by_id[7].score - 0.0) < 1e-12,
        f"chunk1={by_id[1].score:.4f}（期望 0.50） chunk7={by_id[7].score:.4f}（期望 0.0）",
    )

    # ---- 两路索引错位守卫 ----
    same_a = Index([chunk(1), chunk(2)], [{0: 1.0}, {0: 1.0}])
    same_b = Index([chunk(1), chunk(2)], [{0: 1.0}, {0: 1.0}])
    skewed = Index([chunk(1), chunk(5)], [{0: 1.0}, {0: 1.0}])

    try:
        assert_aligned([same_a, same_b])
        ok, detail = True, "同源的两路索引放行"
    except ValueError as exc:
        ok, detail = False, f"同源的索引被误杀：{exc}"
    check("对齐守卫：同一份切块产出的两路索引放行", ok, detail)

    try:
        assert_aligned([same_a, skewed])
        ok, detail = False, "错位的两路索引被放过了"
    except ValueError as exc:
        ok, detail = True, f"拦住了：{exc}"
    check("对齐守卫：chunk_id 错位的两路索引报错", ok, detail)

    # ---- 退化臂守卫：切不出 token 的问句不许投票 ----
    class _MuteEmbedder:
        """对某个问句返回**空向量** —— 模拟「切完 token 为空 / 全部 OOV」。

        空向量的后果：给每个块都打同一个分（0），排序退化成「按入库顺序」，
        但它**照样会投票**，而且那张「第 1 名」的票在融合里和真票等值。
        """

        name = "mute"

        def __init__(self, dead: str | None) -> None:
            self.dead = dead

        def fit(self, texts: list[str]) -> None:
            return None

        def encode(self, texts: list[str]) -> list[dict[int, float]]:
            return [{0: 1.0} for _ in texts]

        def encode_queries(self, texts: list[str]) -> list[dict[int, float]]:
            return [{} if text == self.dead else {0: 1.0} for text in texts]

        def state(self) -> dict:
            return {"name": self.name}

    DEAD = "<<切不出token>>"
    probe = Index([chunk(1), chunk(2), chunk(3)], [{0: 1.0}, {0: 0.5}, {0: 0.2}])
    alive = LoadedArm("alive", probe, _MuteEmbedder(None), True)  # 永不哑
    mute = LoadedArm("mute", probe, _MuteEmbedder(DEAD), True)  # 碰到 DEAD 就哑
    opts = FusionOptions()

    hits = retrieve("正常问句", [alive, mute], 3, opts, None)
    check(
        "两路都有信号时，两路都投票（守卫不能误伤正常路径）",
        all(len(hit.votes) == 2 for hit in hits),
        f"票数 {[len(hit.votes) for hit in hits]}",
    )

    with contextlib.redirect_stderr(io.StringIO()) as captured:
        hits = retrieve(DEAD, [alive, mute], 3, opts, None)
    check(
        "切不出 token 的那一路被摘掉，不投票",
        all(len(hit.votes) == 1 and hit.votes[0].tier == "alive" for hit in hits),
        f"票源 {[[v.tier for v in hit.votes] for hit in hits]}",
    )
    check(
        "摘掉的时候在 stderr 说清是哪一路、为什么",
        "mute" in captured.getvalue() and "token" in captured.getvalue(),
        f"stderr = {captured.getvalue().strip()[:90]!r}",
    )

    try:
        with contextlib.redirect_stderr(io.StringIO()):
            retrieve(DEAD, [mute], 3, opts, None)
        ok, detail = False, "所有路都没信号，却还是给了一份结果"
    except SystemExit as exc:
        ok, detail = True, f"停住了：{exc}"
    check("所有路都没信号 → 报错退出，不给「看起来正常的错答案」", ok, detail)

    # ---- 汇总 ----
    for name, ok, detail in results:
        print(f"{'✓' if ok else '✗'}  {name}")
        if detail:
            print(f"     {detail}")
    failed = sum(1 for _, ok, _ in results if not ok)
    print(f"\n自证 {len(results) - failed}/{len(results)} 通过")
    return 1 if failed else 0


def cmd_inspect(corpus_dir: Path, tier: str, rebuild: bool) -> None:
    """只走索引侧，不碰 retrieve / generate —— 所以随时能自证。"""
    arms, documents, fingerprint = resolve_arms(corpus_dir, tier, rebuild)
    index = arms[0].index  # 两路同源，切块和抽样看第一路就够

    banner("语料")
    print(f"根目录   {corpus_dir}")
    print(f"文件     {len(documents)} 个 .md")
    print(f"指纹     {fingerprint[:16]}…  （变了才会重建）")

    banner("切块")
    widths = [len(chunk.text) for chunk in index.chunks]
    print(f"chunk    {len(widths)} 条")
    if widths:
        print(f"宽度     平均 {sum(widths) // len(widths)}，最大 {max(widths)}，最小 {min(widths)}")
    sources = sorted({chunk.path for chunk in index.chunks})
    print(f"覆盖     {len(sources)} 个文件")

    banner("向量")
    for arm in arms:
        dims = len({dim for vector in arm.index.vectors for dim in vector})
        origin = "读回现成索引" if arm.reused else "刚重建并落盘"
        print(f"{arm.tier:<7} 维度 {dims:<6} {origin} → {INDEX_ROOT / arm.tier}")
    if len(arms) > 1:
        print(f"对齐     两路 chunk_id 逐条相同（{len(index)} 块），融合据此配对")

    banner("抽样（左列是原文行号，用来核 start_line/end_line 指得对不对）")
    picks = [0, len(index.chunks) // 2] if len(index.chunks) > 1 else [0]
    for i in picks:
        if i >= len(index.chunks):
            continue
        chunk = index.chunks[i]
        print(f"\n{chunk.cite}")
        for offset, line in enumerate(chunk.text.splitlines()[:12]):
            print(f"  {chunk.start_line + offset:>5} │ {line}")
        if len(chunk.text.splitlines()) > 12:
            print(f"        │ … 共 {len(chunk.text.splitlines())} 行")

    print(
        "\n索引这一段是通的。检索另跑："
        '`python3 rag.py "你的问题" -k 3`；'
        "`--tier hybrid` 看两路融合，`--selftest` 只验融合的代数。"
    )


def cmd_ask(
    question: str,
    corpus_dir: Path,
    tier: str,
    rebuild: bool,
    k: int,
    show_prompt: bool,
    live: bool,
    options: FusionOptions,
    instruction: bool | None = None,
) -> None:
    arms, _documents, _fingerprint = resolve_arms(corpus_dir, tier, rebuild)
    hits = retrieve(question, arms, k, options, instruction)

    label = tier if len(arms) == 1 else f"{tier} · {options.label}"
    origin = "读回索引" if all(arm.reused for arm in arms) else "刚重建"
    banner(f"检索 · {label} · k={k} · 库 {len(arms[0].index)} 块 · {origin}")
    if not hits:
        print("一条都没命中。")
    show_hits(hits)

    prompt = build_prompt(question, hits)
    if show_prompt:
        banner("Augment：拼给生成器的 prompt")
        print(prompt)

    if live:
        llm = bind_llm(True)
    else:
        cites = "、".join(f"[{i}]" for i in range(1, len(hits) + 1)) or "无"
        llm = bind_llm(
            False,
            [
                f"[mock] 脚本化回复，不是真生成。检索到 {len(hits)} 条材料（{cites}）。\n"
                "要真答案：export ANTHROPIC_API_KEY 之后加 --live。"
            ],
        )

    banner("生成")
    print(llm.complete(prompt, system=SYSTEM))


def cmd_gold(
    corpus_dir: Path,
    tier: str,
    rebuild: bool,
    k: int,
    options: FusionOptions,
    instruction: bool | None = None,
) -> None:
    gold = json.loads(GOLD_PATH.read_text(encoding="utf-8"))
    arms, _documents, _fingerprint = resolve_arms(corpus_dir, tier, rebuild)
    label = tier if len(arms) == 1 else f"{tier} · {options.label}"

    banner(f"黄金问答 · hit@{k} · {label}")
    passed = 0
    for item in gold["questions"]:
        hits = retrieve(item["q"], arms, k, options, instruction)
        top = hits[0].chunk.path if hits else "—"
        ok = any(item["expect_path_contains"] in hit.chunk.path for hit in hits)
        passed += ok
        print(f"{'✓' if ok else '✗'}  {item['q']}")
        print(f"     期望含 {item['expect_path_contains']}  ·  top1 = {top}")
    total = len(gold["questions"])
    print(f"\nhit@{k} = {passed}/{total}")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="最小 RAG：embedding → 检索 → 生成（不用框架）",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("question", nargs="?", help="问句。--inspect / --gold 时可以不给")
    parser.add_argument("-k", type=int, default=5, help="取前 k 块（默认 5）")
    parser.add_argument(
        "--tier",
        choices=[*HYBRID_TIERS, "hybrid"],
        default="tfidf",
        help="向量档位；hybrid = tfidf + dense 两路各自检索再融合",
    )
    parser.add_argument(
        "--fusion",
        choices=sorted(FUSION_METHODS),
        default="rrf",
        help="融合方式（只对 --tier hybrid 有意义）："
        "rrf 排名融合（只看名次，不用归一化）/ score 分数融合（min-max 归一化后加权）",
    )
    parser.add_argument(
        "--pool",
        type=int,
        default=50,
        help="hybrid 时每路先各召回多少条再融合（必须 ≥ -k）。各取 top-k 再合，"
        "等于把候选池砍到 2k，融合本来能救回来的块根本进不来",
    )
    parser.add_argument("--rrf-k", type=int, default=DEFAULT_RRF_K, help="RRF 平滑项（默认 60）")
    parser.add_argument(
        "--alpha", type=float, default=0.5, help="score 融合里 tfidf 的权重，dense 拿 1-alpha"
    )
    parser.add_argument("--corpus", type=Path, default=DEFAULT_CORPUS, help="语料目录")
    parser.add_argument("--rebuild", action="store_true", help="强制重建索引")
    parser.add_argument("--inspect", action="store_true", help="只看语料/切块/向量，不检索")
    parser.add_argument("--show-prompt", action="store_true", help="打印拼给生成器的 prompt")
    parser.add_argument("--gold", action="store_true", help="跑黄金问答，报 hit@k")
    parser.add_argument(
        "--selftest",
        action="store_true",
        help="只自证融合层的代数（不碰语料、不加载模型）；想验收益看 --gold",
    )
    parser.add_argument(
        "--query-instruction",
        action=argparse.BooleanOptionalAction,
        default=None,
        help="query 侧贴不贴 bge 的检索指令 `为这个句子生成表示以用于检索相关文章：`"
        "（默认贴，模型卡要求 query 贴、passage 不贴）。实测是个交换：贴了让两条语义题"
        "排名变好，但 HW1 那条从第 5 掉到第 12，净 hit@5 5/6 → 4/6。只对 --tier dense 有意义；"
        "两边切换不用 --rebuild（文档向量与指令无关）。",
    )
    add_live_flag(parser)
    args = parser.parse_args(argv)

    if args.selftest:
        return cmd_selftest()  # 不碰语料，所以放在 --corpus 检查之前

    corpus_dir = args.corpus.resolve()
    if not corpus_dir.is_dir():
        parser.error(f"--corpus 不是目录：{corpus_dir}")

    if args.tier == "hybrid" and args.pool < args.k:
        parser.error(
            f"--pool {args.pool} 比 -k {args.k} 还小：融合要先把池子放大，"
            f"池子比要取的结果还少就没有融合可言了"
        )
    options = FusionOptions(
        method=args.fusion, pool=args.pool, rrf_k=args.rrf_k, alpha=args.alpha
    )

    try:
        if args.inspect:
            cmd_inspect(corpus_dir, args.tier, args.rebuild)
        elif args.gold:
            cmd_gold(corpus_dir, args.tier, args.rebuild, args.k, options, args.query_instruction)
        elif args.question:
            cmd_ask(
                args.question,
                corpus_dir,
                args.tier,
                args.rebuild,
                args.k,
                args.show_prompt,
                args.live,
                options,
                args.query_instruction,
            )
        else:
            parser.error("给一个问题，或者用 --inspect / --gold / --selftest")
    except NotImplementedError as exc:
        print(f"\n还没写：{exc}\n", flush=True)
        return 2
    except SystemExit as exc:
        if isinstance(exc.code, str):
            print(f"\n{exc.code}\n", flush=True)
            return 2
        raise
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
