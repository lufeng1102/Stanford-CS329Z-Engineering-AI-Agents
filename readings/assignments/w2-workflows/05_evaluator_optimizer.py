#!/usr/bin/env python3
"""5. 评估器–优化器：一个模型生成，另一个按标准给反馈，循环直到过线或触顶。

笔记：没有可操作标准就不要上；必须有停止条件，否则是烧 token 的死循环。
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from llm import CompleteFn, add_live_flag, banner, bind_llm, extract_tag

MAX_ROUNDS = 3
CRITERIA = (
    "1. 必须出现「不用框架」\n"
    "2. 必须出现可数的评测（例如 N 条黄金问答）\n"
    "3. 不超过 80 字"
)


def generate(brief: str, feedback: str, complete: CompleteFn) -> str:
    extra = f"\n上一轮反馈：\n{feedback}" if feedback else ""
    return complete(f"按课题写一段中文草稿。{extra}\n\n课题：{brief}")


def evaluate(draft: str, complete: CompleteFn) -> tuple[bool, str]:
    raw = complete(
        "按标准评审草稿。先给结论再给意见。\n"
        f"标准：\n{CRITERIA}\n"
        "<verdict>PASS 或 FAIL</verdict>\n"
        "<feedback>若 FAIL，写一条可执行修改；若 PASS，写 OK</feedback>\n\n"
        f"草稿：\n{draft}"
    )
    verdict = extract_tag(raw, "verdict").upper()
    feedback = extract_tag(raw, "feedback")
    return verdict.startswith("PASS"), feedback


def refine(brief: str, complete: CompleteFn, max_rounds: int = MAX_ROUNDS) -> str:
    feedback = ""
    draft = ""
    for round_id in range(1, max_rounds + 1):
        draft = generate(brief, feedback, complete)
        print(f"\n— generate r{round_id} —\n{draft}")
        ok, feedback = evaluate(draft, complete)
        print(f"verdict r{round_id}: {'PASS' if ok else 'FAIL'} | {feedback}")
        if ok:
            return draft
    raise SystemExit(f"评估器循环触顶（{max_rounds} 轮）仍未 PASS。最后草稿：\n{draft}")


MOCK_REPLIES = [
    "我们做邮件问答 agent，用大模型直接答。",
    "<verdict>FAIL</verdict><feedback>写明不用框架，并给出条数化的评测。</feedback>",
    "手写 RAG，不用框架；先钉 10 条黄金问答看引用命中。",
    "<verdict>PASS</verdict><feedback>OK</feedback>",
]


def main() -> None:
    parser = add_live_flag(argparse.ArgumentParser(description=__doc__))
    args = parser.parse_args()
    llm = bind_llm(args.live, MOCK_REPLIES)

    banner("evaluator–optimizer · 提案草稿过三条标准")
    brief = "CS329Z 项目：公司邮件档案上的检索问答。"
    print("\nfinal:\n", refine(brief, llm.complete))


if __name__ == "__main__":
    main()
