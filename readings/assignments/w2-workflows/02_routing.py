#!/usr/bin/env python3
"""2. 路由：先分类，再送到专门下游或不同模型。

笔记例子：简单/常见 → 小模型；难/少见 → 强模型。
分类失败，后面全错——所以 selection 必须能解析，未知类直接停。
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from llm import CompleteFn, add_live_flag, banner, bind_llm, extract_tag

ROUTES = {
    "calendar": "这是日程类问题。只根据邮件里的时间地点回答，不要编造没出现的会议。",
    "attachment": "这是附件类问题。只根据附件文件名和正文提及处回答，不要假装读过二进制。",
    "chitchat": "这是闲聊。简短拒绝检索，告诉用户这不是邮件档案能答的。",
}


def route(ticket: str, routes: dict[str, str], complete: CompleteFn) -> tuple[str, str]:
    selector = (
        "从下列类别中选一个：{names}\n"
        "先写理由，再按 XML 输出选择。\n"
        "<reasoning>一句话</reasoning>\n"
        "<selection>类别名</selection>\n\n"
        "邮件问题：\n{ticket}"
    ).format(names=", ".join(routes), ticket=ticket)
    raw = complete(selector)
    selection = extract_tag(raw, "selection").strip().lower()
    reasoning = extract_tag(raw, "reasoning")
    if selection not in routes:
        raise SystemExit(f"未知路由 {selection!r}。原文：{raw[:200]}")
    answer = complete(f"{routes[selection]}\n\n用户问题：\n{ticket}")
    return selection, f"{reasoning}\n---\n{answer}"


MOCK_REPLIES = [
    "<reasoning>问的是周会几点。</reasoning>\n<selection>calendar</selection>",
    "周三 14:00 在 Skilling，来自 9/22 Diyi 的邮件。",
    "<reasoning>问 PDF 附件。</reasoning>\n<selection>attachment</selection>",
    "附件 lecture01.pdf 在 John 9/23 那封里，正文没贴页数。",
    "<reasoning>天气与邮件无关。</reasoning>\n<selection>chitchat</selection>",
    "这不是邮件档案能答的，请换一个和信件内容有关的问题。",
]


def main() -> None:
    parser = add_live_flag(argparse.ArgumentParser(description=__doc__))
    args = parser.parse_args()
    llm = bind_llm(args.live, MOCK_REPLIES)

    banner("routing · 日程 / 附件 / 闲聊")
    tickets = [
        "下周 CS329Z 上课是几点？在哪？",
        "John 那封邮件的 PDF 附件叫什么？",
        "明天北京下雨吗？",
    ]
    for ticket in tickets:
        kind, body = route(ticket, ROUTES, llm.complete)
        print(f"\n[{kind}] {ticket}\n{body}")


if __name__ == "__main__":
    main()
