#!/usr/bin/env python3
"""4. 编排器–工作者：中央 LLM 动态拆任务，workers 执行，再汇总。

和并行化的差别：子任务不是预先固定的。这次要动哪些文件，看这一次输入。
"""

from __future__ import annotations

import argparse
import json
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from llm import CompleteFn, add_live_flag, banner, bind_llm, extract_tag

REPO = {
    "llm.py": "complete() 调用 Anthropic；ScriptedLLM 按序 pop。",
    "01_prompt_chaining.py": "chain() 逐步调用 complete，gate 检查提纲条数。",
    "02_routing.py": "route() 先分类再走 calendar/attachment/chitchat。",
}


def plan(task: str, files: list[str], complete: CompleteFn) -> list[dict]:
    prompt = (
        "你是编排器。根据任务决定要改哪些文件、每文件做什么。\n"
        f"已知文件：{', '.join(files)}\n"
        "只输出 XML：\n"
        "<plan>[{\"file\": \"...\", \"instruction\": \"...\"}, ...]</plan>\n\n"
        f"任务：{task}"
    )
    raw = complete(prompt)
    blob = extract_tag(raw, "plan")
    items = json.loads(blob)
    if not isinstance(items, list) or not items:
        raise SystemExit(f"编排器没有给出任务列表：{raw[:200]}")
    return items


def run_worker(item: dict, complete: CompleteFn) -> str:
    path = item["file"]
    src = REPO.get(path, "(文件不存在)")
    prompt = (
        f"文件 {path} 当前摘要：\n{src}\n\n"
        f"按这条指令改一版摘要（两句话以内）：\n{item['instruction']}"
    )
    return f"{path}: {complete(prompt)}"


def orchestrate(task: str, complete: CompleteFn, n_workers: int = 3) -> str:
    items = plan(task, list(REPO), complete)
    print("plan:", json.dumps(items, ensure_ascii=False, indent=2))
    with ThreadPoolExecutor(max_workers=n_workers) as pool:
        parts = list(pool.map(lambda it: run_worker(it, complete), items))
    synthesis_prompt = (
        "把下面各文件的改动收成一段提交说明。不要列文件以外的事。\n\n"
        + "\n".join(parts)
    )
    return complete(synthesis_prompt)


MOCK_REPLIES = {
    "你是编排器": (
        '<plan>[{"file": "llm.py", "instruction": "补上超时说明"}, '
        '{"file": "02_routing.py", "instruction": "未知类要失败而不是默默走 chitchat"}]</plan>'
    ),
    "文件 llm.py": "complete 60s 超时；HTTP 错误带前 400 字。",
    "文件 02_routing.py": "selection 不在 ROUTES 就 SystemExit。",
    "提交说明": "超时与未知路由都变成硬失败，避免静默走错下游。",
}


def main() -> None:
    parser = add_live_flag(argparse.ArgumentParser(description=__doc__))
    args = parser.parse_args()
    llm = bind_llm(args.live, MOCK_REPLIES)

    banner("orchestrator–workers · 跨文件改代码")
    task = "让失败更吵：API 超时和未知路由都不要默默继续。"
    print("\nsynthesis:\n", orchestrate(task, llm.complete))


if __name__ == "__main__":
    main()
