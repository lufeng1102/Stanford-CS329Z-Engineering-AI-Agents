#!/usr/bin/env python3
"""1. 提示词链：固定顺序，前一步输出 → 后一步输入，中间可加程序化 gate。

笔记例子：先写提纲 → 检查提纲是否达标 → 再按提纲成文。
gate 不过就停，不要把垃圾传下去。
"""

from __future__ import annotations

import argparse
import sys
from collections.abc import Callable
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from llm import CompleteFn, add_live_flag, banner, bind_llm

Gate = Callable[[str], tuple[bool, str]]


def chain(
    seed: str,
    steps: list[str],
    complete: CompleteFn,
    gates: dict[int, Gate] | None = None,
) -> str:
    """steps[i] 是第 i 步的指令。gates 的 key 是刚完成的步号（从 1 起）。"""
    gates = gates or {}
    result = seed
    for i, instruction in enumerate(steps, 1):
        prompt = f"{instruction}\n\nInput:\n{result}"
        result = complete(prompt)
        print(f"\n— step {i} —\n{result}")
        if i in gates:
            passed, reason = gates[i](result)
            print(f"gate {i}: {'PASS' if passed else 'FAIL'} ({reason})")
            if not passed:
                raise SystemExit(f"chain 在 step {i} 被 gate 拦住：{reason}")
    return result


def outline_has_three_bullets(text: str) -> tuple[bool, str]:
    bullets = [ln for ln in text.splitlines() if ln.strip().startswith(("-", "*"))]
    if len(bullets) >= 3:
        return True, f"{len(bullets)} bullets"
    return False, f"提纲只有 {len(bullets)} 条，需要 ≥3"


MOCK_REPLIES = [
    "- 问题：邮件档案问答容易幻觉\n- 方法：手写 RAG，不用框架\n- 评测：10 条黄金问答 + 引用命中",
    "CS329Z 提案草稿：用公司邮件档案做检索问答。问题是单次 LLM 会编日期和附件。"
    "方法是 embedding → 检索 → 带引用生成，控制逻辑写在 Python。"
    "评测先钉 10 条黄金问答，看引用是否命中原文，而不是看一次 demo 能不能跑通。",
]


def main() -> None:
    parser = add_live_flag(argparse.ArgumentParser(description=__doc__))
    args = parser.parse_args()
    llm = bind_llm(args.live, MOCK_REPLIES)

    banner("prompt chaining · 提纲过门再成文")
    steps = [
        "根据下面的课题写一份三条提纲，每条一行，用 '- ' 开头。只输出提纲。",
        "按提纲写成一段中文提案草稿（不超过 120 字）。不要加标题。",
    ]
    seed = "课题：为 CS329Z 写一份邮件档案 RAG 的项目提案。"
    final = chain(
        seed,
        steps,
        llm.complete,
        gates={1: outline_has_three_bullets},
    )
    print("\nfinal:\n", final)


if __name__ == "__main__":
    main()
