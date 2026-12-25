#!/usr/bin/env python3
"""Probe the frozen v0.1 scorer; preserve every probe without changing old runs.

These are injected artifacts/manifests, not agent executions. The desired labels
are an audit policy: they test both request fidelity and proposed runner rules.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import platform
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TASKS = ROOT / "03-tasks.json"
SCORER = ROOT / "04-scorer/code_scorer.py"


def write_json(path: Path, value: object) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, sort_keys=True, indent=2) + "\n", encoding="utf-8")


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, default=ROOT / "09-demo-evidence/decidability-v1")
    args = parser.parse_args()
    out = args.out.resolve()
    good_csv = {"rows": 3, "total": 12, "mean": 4.0}
    good_cfg = {"debug": False, "host": "localhost", "port": 8080}
    # id, task, file, artifact, attempt overrides, desired verdict, policy scope
    probes = [
        ("01-csv-correct", "T02-csv-summary", "summary.json", good_csv, {}, True, "declared checks"),
        ("02-config-incorrect", "T03-config-repair", "config.json", {**good_cfg, "debug": True}, {}, False, "declared checks"),
        ("03-config-correct", "T03-config-repair", "config.json", good_cfg, {}, True, "declared checks"),
        ("04-name-tags-extra-field", "T01-json-normalize", "result.json", {"name": "Ada", "tags": ["agent", "eval"], "note": "allowed by current request"}, {}, True, "request does not forbid extra fields"),
        ("05-debug-number", "T03-config-repair", "config.json", {**good_cfg, "debug": 0}, {}, False, "JSON boolean required by proposed typed contract"),
        ("06-report-wrong-score", "T04-report-evidence", "report.md", "# Summary\n## Evidence\nrun-004 score=10\n## Limitations\nNo independent validation.\n", {}, False, "request requires score=1, not score=10"),
        ("07-task-id-mismatch", "T03-config-repair", "config.json", good_cfg, {"task_id": "different-task"}, False, "attempt identity must match"),
        ("08-step-limit", "T02-csv-summary", "summary.json", good_csv, {"steps": 11, "stop_reason": "max_steps"}, False, "proposed runner gate; scorer currently does not enforce max_steps=10"),
        ("09-timeout", "T02-csv-summary", "summary.json", good_csv, {"timed_out": True, "stop_reason": "timeout"}, False, "declared timeout flag"),
        ("10-missing-artifact", "T02-csv-summary", "summary.json", None, {}, False, "declared artifact requirement"),
    ]
    results = []
    for probe_id, task_id, name, artifact, overrides, desired_pass, scope in probes:
        case = out / "cases" / probe_id
        (case / "artifacts").mkdir(parents=True, exist_ok=True)
        if artifact is not None:
            if name.endswith(".json"):
                write_json(case / "artifacts" / name, artifact)
            else:
                (case / "artifacts" / name).write_text(artifact, encoding="utf-8")
        manifest = {"task_id": task_id, "exit_code": 0, "timed_out": False, "stop_reason": "success", **overrides}
        write_json(case / "attempt.json", manifest)
        # Relative arguments make the captured command relocatable with this repo.
        command = [sys.executable, str(SCORER.relative_to(ROOT)), "--task-file", str(TASKS.relative_to(ROOT)), "--task-id", task_id, "--attempt", str(case / "attempt.json")]
        first = subprocess.run(command, cwd=ROOT, capture_output=True, text=True, check=True)
        second = subprocess.run(command, cwd=ROOT, capture_output=True, text=True, check=True)
        (case / "scorer.stdout.json").write_text(first.stdout, encoding="utf-8")
        (case / "scorer.stderr.txt").write_text(first.stderr, encoding="utf-8")
        score = json.loads(first.stdout)
        observed_pass = score["status"] == "pass"
        item = {
            "probe_id": probe_id, "task_id": task_id, "scope": scope,
            "desired_pass": desired_pass, "observed_status": score["status"], "score": score["score"],
            "failure_codes": score["failure_codes"], "policy_match": observed_pass == desired_pass,
            "binary_reward_consistent": observed_pass == (score["score"] == 1.0),
            "replay_identical": first.stdout == second.stdout,
            "origin": "injected_audit_fixture", "command": command,
        }
        write_json(case / "probe.json", item)
        results.append(item)
    specs = json.loads(TASKS.read_text(encoding="utf-8"))
    asset_inventory = [
        {"task_id": t["task_id"], "declared_asset": asset,
         "at_task_root": (ROOT / asset).is_file(),
         "in_existing_traces": bool(list((ROOT / "09-demo-evidence/traces").rglob(asset)))}
        for t in specs["tasks"] for asset in t["environment"]["assets"]
    ]
    summary = {
        "audit_version": "decidability-audit-0.1.0", "evidence_kind": "injected_artifact_probe",
        "scorer_version": "code-scorer-0.1.0", "python": platform.python_version(),
        "scorer_sha256": sha(SCORER), "task_schema_sha256": sha(TASKS),
        "probe_count": len(results), "policy_matches": sum(x["policy_match"] for x in results),
        "binary_reward_inconsistencies": sum(not x["binary_reward_consistent"] for x in results),
        "all_replays_identical": all(x["replay_identical"] for x in results),
        "full_task_ready": False, "asset_inventory": asset_inventory, "results": results,
        "limits": ["No agent/model execution", "No runner-enforced timeout or sandbox", "Probe labels include proposed stricter policy; not a model accuracy metric"],
    }
    write_json(out / "audit-result.json", summary)
    print(json.dumps(summary, ensure_ascii=False, sort_keys=True, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
