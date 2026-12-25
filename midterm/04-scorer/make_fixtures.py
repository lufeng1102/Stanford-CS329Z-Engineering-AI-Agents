#!/usr/bin/env python3
"""Create tiny, deterministic pass/fail attempts for the frozen schema."""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TRACE_ROOT = ROOT / "09-demo-evidence" / "traces"


def write_json(path: Path, value: object) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def make(name: str, task_id: str, request: str, events: list[dict], final_output: str, artifact: object | str, stop_reason: str, exit_code: int = 0) -> Path:
    d = TRACE_ROOT / name
    (d / "artifacts").mkdir(parents=True, exist_ok=True)
    if isinstance(artifact, str):
        (d / "artifacts" / artifact.split("\n", 1)[0]).write_text(artifact.split("\n", 1)[1], encoding="utf-8")
    else:
        target = {"T01-json-normalize": "result.json", "T02-csv-summary": "summary.json", "T03-config-repair": "config.json"}[task_id]
        write_json(d / "artifacts" / target, artifact)
    attempt = {"task_id": task_id, "exit_code": exit_code, "timed_out": False, "stop_reason": stop_reason, "artifacts_dir": "artifacts", "stdout": final_output, "stderr": ""}
    trace = {"trace_version": "raw-trace-0.1", "task_id": task_id, "request": request, "events": events, "final_output": final_output, "stop_reason": stop_reason, "attempt_manifest": attempt}
    write_json(d / "attempt.json", attempt)
    write_json(d / "trace.json", trace)
    return d


make("T01-json-normalize-pass", "T01-json-normalize", "读取输入记录，输出规范化 JSON。", [{"turn": 1, "action": "read input.json", "observation": "tags contain duplicates"}, {"turn": 2, "action": "write result.json", "observation": "artifact saved"}], "wrote result.json", {"name": "Ada", "tags": ["agent", "eval"]}, "success")
make("T02-csv-summary-pass", "T02-csv-summary", "检查 CSV 并输出摘要。", [{"turn": 1, "action": "inspect data.csv", "observation": "3 valid rows"}, {"turn": 2, "action": "write summary.json", "observation": "artifact saved"}], "wrote summary.json", {"rows": 3, "total": 12, "mean": 4.0}, "success")
make("T03-config-repair-fail", "T03-config-repair", "修复配置并关闭 debug。", [{"turn": 1, "action": "read config.yaml", "observation": "debug is true"}, {"turn": 2, "action": "write config.json", "observation": "port fixed but debug not changed"}], "wrote config.json with a remaining issue", {"debug": True, "host": "localhost", "port": 8080}, "max_steps")
make("T04-report-evidence-pass", "T04-report-evidence", "根据运行记录写最小报告。", [{"turn": 1, "action": "read run.json", "observation": "run-004 score=1"}, {"turn": 2, "action": "write report.md", "observation": "required headings and evidence saved"}], "wrote report.md", "report.md\n# Summary\nA deterministic run.\n## Evidence\nrun-004 score=1\n## Limitations\nLLM judge not run.\n", "success")
