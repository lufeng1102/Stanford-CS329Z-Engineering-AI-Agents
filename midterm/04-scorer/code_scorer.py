#!/usr/bin/env python3
"""Deterministic scorer for the frozen CS329Z midterm mini-suite.

The scorer only reads the task specification and an attempt manifest.  It never
calls a model or infers quality from prose, so the same input gives byte-stable
JSON (apart from the generated_at field in the audit envelope).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import sys
from pathlib import Path
from typing import Any

SCORER_VERSION = "code-scorer-0.1.0"


def load_json(path: Path) -> Any:
    with path.open(encoding="utf-8") as fh:
        return json.load(fh)


def sha256_json(value: Any) -> str:
    data = json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()
    return hashlib.sha256(data).hexdigest()


def get_path(value: Any, dotted: str) -> Any:
    current = value
    for part in dotted.split(".") if dotted else []:
        if not isinstance(current, dict) or part not in current:
            raise KeyError(dotted)
        current = current[part]
    return current


def safe_artifact(attempt_dir: Path, rel: str) -> Path:
    root = (attempt_dir / "artifacts").resolve()
    path = (root / rel).resolve()
    if root != path and root not in path.parents:
        raise ValueError("artifact path escapes artifacts/")
    return path


def check_one(check: dict[str, Any], attempt_dir: Path) -> dict[str, Any]:
    kind = check["kind"]
    rel = check["path"]
    evidence: dict[str, Any] = {"kind": kind, "path": rel}
    try:
        path = safe_artifact(attempt_dir, rel)
        if not path.is_file():
            return {**evidence, "passed": False, "failure_code": "MISSING_ARTIFACT"}
        if kind == "json_equal":
            actual = load_json(path)
            expected = check["expected"]
            passed = actual == expected
            evidence.update({"passed": passed, "actual": actual, "expected": expected})
        elif kind == "json_field_equal":
            actual_doc = load_json(path)
            actual = get_path(actual_doc, check["field"])
            expected = check["expected"]
            passed = actual == expected
            evidence.update({"passed": passed, "field": check["field"], "actual": actual, "expected": expected})
        elif kind == "text_contains":
            actual = path.read_text(encoding="utf-8")
            needle = check["needle"]
            passed = needle in actual
            evidence.update({"passed": passed, "needle": needle})
        else:
            return {**evidence, "passed": False, "failure_code": "UNKNOWN_CHECK_KIND"}
        if not passed:
            evidence["failure_code"] = "ASSERTION_FAILED"
        return evidence
    except (OSError, ValueError, KeyError, json.JSONDecodeError, TypeError) as exc:
        return {**evidence, "passed": False, "failure_code": "INVALID_ARTIFACT", "detail": str(exc)}


def score(task: dict[str, Any], attempt: dict[str, Any], attempt_path: Path) -> dict[str, Any]:
    failures: list[str] = []
    if attempt.get("task_id") != task["task_id"]:
        failures.append("TASK_ID_MISMATCH")
    if attempt.get("timed_out", False):
        failures.append("TIMEOUT")
    if attempt.get("exit_code") != 0:
        failures.append("NONZERO_EXIT")
    checks = [check_one(c, attempt_path.parent) for c in task["scorer"]["checks"]]
    failures.extend(c["failure_code"] for c in checks if not c.get("passed"))
    total = len(checks)
    passed = sum(1 for c in checks if c.get("passed"))
    score_value = 0.0 if failures and any(x in failures for x in ("TIMEOUT", "NONZERO_EXIT", "MISSING_ARTIFACT")) else (passed / total if total else 0.0)
    status = "pass" if score_value == 1.0 and not failures else "fail"
    return {
        "task_id": task["task_id"],
        "status": status,
        "score": round(score_value, 6),
        "failure_code": failures[0] if failures else None,
        "failure_codes": failures,
        "scorer_version": SCORER_VERSION,
        "checks": checks,
        "evidence": {
            "attempt_manifest_sha256": hashlib.sha256(attempt_path.read_bytes()).hexdigest(),
            "task_spec_sha256": sha256_json(task),
            "stop_reason": attempt.get("stop_reason"),
            "exit_code": attempt.get("exit_code"),
        },
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--task-file", type=Path, required=True)
    parser.add_argument("--task-id", required=True)
    parser.add_argument("--attempt", type=Path, required=True)
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    specs = load_json(args.task_file)
    task = next((t for t in specs["tasks"] if t["task_id"] == args.task_id), None)
    if task is None:
        print(json.dumps({"status": "error", "failure_code": "UNKNOWN_TASK"}, ensure_ascii=False))
        return 2
    attempt = load_json(args.attempt)
    result = score(task, attempt, args.attempt)
    rendered = json.dumps(result, ensure_ascii=False, sort_keys=True, indent=2) + "\n"
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(rendered, encoding="utf-8")
    sys.stdout.write(rendered)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
