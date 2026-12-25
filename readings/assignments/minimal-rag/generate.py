"""Augment + 生成 —— 链上最后两环，也是唯一有模型参与的一处。

RAG 论文的三步是 Retrieve → **Augment** → Generate。Retrieve 在 `retrieve.py`，
这里做中间那个 Augment（`build_prompt`）和后面的 Generate（`answer`）。

`build_prompt` 是纯字符串拼接、零成本、可离线；`answer` 是唯一联网的一行。
切口划在这里，所以 `rag.py --show-prompt` 能让你零成本看到 Augment 的全部产出。
"""

from __future__ import annotations

from llm_bridge import LLM
from retrieve import Hit

SYSTEM = (
    "你是一个严格依据给定材料回答问题的助手。"
    "只使用材料中明确写出的事实，不使用你自己的知识，不推测、不补全。"
    "每条结论后面必须标出它来自哪几段材料，格式如 [2] 或 [1][3]。"
    "材料不足以回答时，直接说明「材料里没有」，不要猜。"
)


def _render_materials(hits: list[Hit]) -> str:
    """每段材料编号 `[n]`，紧跟它的 `path:start-end`，再是正文。"""
    return "\n\n".join(
        f"[{rank}] {hit.chunk.cite}\n{hit.chunk.text.strip()}"
        for rank, hit in enumerate(hits, start=1)
    )


def build_prompt(question: str, hits: list[Hit]) -> str:
    """把命中的 chunk 拼成生成器的上下文 —— 论文里的 Augment 这一步。

    **计算逻辑**

    输入是已经按 score 降序排好的 `hits`，所以这里**不排序、不筛选、不截断** ——
    纯粹的排版。`[1]` 就是检索器认为最相关的那段，顺序即相关性，原样保留。

    两件事分开做：

    1. **材料区**：`_render_materials` 逐段排版，编号用 `enumerate(..., start=1)` 生成，
       与 `cite` 一起构成 `[n] path:start-end`。编号是给模型引用用的，
       cite 是给你核对引用用的 —— 两者缺一，grounding 就没法检验。
    2. **指令区**：复述三条硬约束（只依据材料 / 标 `[n]` / 材料不足就承认）。

    分行原因：材料区随查询变，指令区恒定。约束不写进 `SYSTEM` 而在这里再写一遍，
    是因为长上下文末尾的指令更容易被遵守 —— 材料越长，这一句越重要。

    材料为空时走另一条分支：不拼空的材料区，而是明说「没有检索到」，
    并要求它回答「材料里没有」而不是自由发挥。把 `hits == []` 当正常输入处理，
    因为生词查询（TF-IDF 全 OOV）真的会产出空 hit。

    K 固定、只生成一次 —— RAG-Sequence 的简化版，不边缘化、不训 retriever。
    """
    if not hits:
        return (
            "没有检索到任何材料。\n\n"
            "---\n"
            f"问题：{question}\n"
            "要求：没有材料可以依据，请直接说明「材料里没有相关内容」，"
            "不要用你自己的知识回答。可以指出换哪个关键词可能有帮助。"
        )

    return (
        f"以下是从本地语料检索到的 {len(hits)} 段材料。"
        "每段以 [n] 开头，后面是来源（相对仓库根的路径:起止行号）。\n\n"
        f"{_render_materials(hits)}\n\n"
        "---\n"
        f"问题：{question}\n"
        "要求：只依据上面给出的材料回答，不要用你自己的知识补；\n"
        "      每条结论后面标出用到的材料编号，如 [2]；\n"
        "      材料不足以回答就直说「材料里没有」，不要猜。"
    )


def answer(question: str, hits: list[Hit], llm: LLM) -> str:
    """一次 chat completion。K 固定，所以只调一次。"""
    return llm.complete(build_prompt(question, hits), system=SYSTEM)

