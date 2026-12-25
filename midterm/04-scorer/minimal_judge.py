#!/usr/bin/env python3
"""Minimal LLM-judge adapter.

It builds and records a frozen rubric prompt.  Without an explicitly supplied
model response it exits cleanly with status ``not_run``; it never fabricates a
judge score when no API is configured.  A response file can later be supplied
for strict JSON parsing and audit.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
from typing import Any

JUDGE_VERSION = "minimal-judge-0.1.0"
RUBRIC = {
    "task_completion": "0=not completed, 1=partial, 2=complete",
    "evidence_consistency": "0=no evidence, 1=partial, 2=evidence supports claims",
    "format_constraints": "0=violates hard constraints, 1=minor deviation, 2=fully compliant",
}


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--trace", type=Path, required=True)
    p.add_argument("--code-score", type=Path, required=True)
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--model", default="UNCONFIGURED")
    p.add_argument("--temperature", type=float, default=0.0)
    p.add_argument("--response-file", type=Path)
    args = p.parse_args()
    trace = json.loads(args.trace.read_text(encoding="utf-8"))
    code_score = json.loads(args.code_score.read_text(encoding="utf-8"))
    prompt_obj: dict[str, Any] = {
        "instruction": "Return JSON only with integer scores and one evidence sentence per rubric dimension.",
        "rubric": RUBRIC,
        "request": trace.get("request"),
        "events": trace.get("events", []),
        "final_output": trace.get("final_output"),
        "code_score": {"status": code_score.get("status"), "score": code_score.get("score")},
    }
    prompt = json.dumps(prompt_obj, ensure_ascii=False, sort_keys=True, indent=2)
    result: dict[str, Any] = {
        "judge_version": JUDGE_VERSION,
        "status": "not_run",
        "reason": "NO_LLM_RESPONSE_SUPPLIED",
        "model": args.model,
        "temperature": args.temperature,
        "prompt_sha256": hashlib.sha256(prompt.encode()).hexdigest(),
        "prompt": prompt,
        "rubric": RUBRIC,
        "code_score_path": str(args.code_score),
    }
    if args.response_file:
        try:
            response = json.loads(args.response_file.read_text(encoding="utf-8"))
            required = {"task_completion", "evidence_consistency", "format_constraints"}
            if set(response) != required or any(type(response[k]) is not int or not 0 <= response[k] <= 2 for k in required):
                result.update({"status": "error", "reason": "INVALID_RESPONSE_SCHEMA"})
            else:
                result.update({"status": "parsed", "response": response})
        except (OSError, json.JSONDecodeError) as exc:
            result.update({"status": "error", "reason": "INVALID_RESPONSE", "detail": str(exc)})
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(result, ensure_ascii=False, sort_keys=True, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, ensure_ascii=False, sort_keys=True, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
