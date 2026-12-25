#!/usr/bin/env python3
"""Replay the smallest pass/fail smoke without an external model."""
from __future__ import annotations

import hashlib
import json
import platform
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TRACE_ROOT = ROOT / "09-demo-evidence" / "traces"
TASK_FILE = ROOT / "03-tasks.json"
SCORER = Path(__file__).with_name("code_scorer.py")
RUNS = [("T02-csv-summary", "T02-csv-summary-pass"), ("T03-config-repair", "T03-config-repair-fail")]


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> int:
    # Recreate the fixed fixtures before scoring, so the command is independently replayable.
    subprocess.run([sys.executable, str(Path(__file__).with_name("make_fixtures.py"))], check=True, cwd=ROOT.parent.parent.parent.parent)
    results = []
    for task_id, run_name in RUNS:
        attempt = TRACE_ROOT / run_name / "attempt.json"
        proc = subprocess.run(
            [sys.executable, str(SCORER), "--task-file", str(TASK_FILE), "--task-id", task_id, "--attempt", str(attempt)],
            check=True, capture_output=True, text=True,
        )
        result = json.loads(proc.stdout)
        results.append({"task_id": task_id, "run": run_name, "status": result["status"], "score": result["score"], "failure_codes": result["failure_codes"]})
    summary = {
        "smoke_version": "smoke-0.1.0",
        "run_id": "midterm-smoke-2026-11-04",
        "replay_command": "python3 04-scorer/run_smoke.py",
        "python": platform.python_version(),
        "platform": platform.platform(),
        "task_schema_sha256": sha256(TASK_FILE),
        "scorer_sha256": sha256(SCORER),
        "results": results,
        "failure_classification": {
            "ASSERTION_FAILED": "artifact exists and parses, but a declared value/text check fails",
            "NONZERO_EXIT": "attempt process exits with a non-zero code",
            "TIMEOUT": "attempt declares timed_out=true",
            "MISSING_ARTIFACT": "declared artifact is absent",
            "INVALID_ARTIFACT": "artifact cannot be parsed or path escapes artifacts/",
        },
    }
    out = ROOT / "09-demo-evidence" / "smoke-result.json"
    out.write_text(json.dumps(summary, ensure_ascii=False, sort_keys=True, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, ensure_ascii=False, sort_keys=True, indent=2))


if __name__ == "__main__":
    main()
