"""Read-only HW1 artifact checks; writes only evidence.json beside this file."""
from __future__ import annotations

import ast
from collections import Counter
from datetime import datetime, timezone, timedelta
import hashlib
import json
from pathlib import Path, PurePosixPath
import platform
import sys
import tomllib
import xml.etree.ElementTree as ET
import zipfile


HERE = Path(__file__).resolve().parent
READINGS = HERE.parent.parent
ROOT = READINGS / "assignments/hw1-harness"
ARCHIVE = ROOT.parent / "hw1-harness-submission-20261030.zip"


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def read_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


manifest = read_json(ARCHIVE.with_suffix(".manifest.json"))
acceptance = read_json(ROOT / "runs/sim-final-20261029-rerun/acceptance.json.txt")
sources = sorted((ROOT / "cs329z_hw1").rglob("*.py"))
source_hashes = {str(p.relative_to(ROOT)): digest(p.read_bytes()) for p in sources}
source_diff = [rel for rel, sha in acceptance["source_sha256"].items()
               if source_hashes.get(rel) != sha]
new_sources = sorted(set(source_hashes) - set(acceptance["source_sha256"]))

with zipfile.ZipFile(ARCHIVE) as archive:
    names = archive.namelist()
    forbidden = []
    for name in names:
        parts = PurePosixPath(name).parts
        if (name.startswith("/") or ".." in parts
                or any(p in {".env", ".lm_cache", ".venv", "__pycache__",
                             ".pytest_cache", ".DS_Store", "tmp"} for p in parts)
                or name.startswith("data/emails/")
                or name.endswith((".pyc", ".pyo"))):
            forbidden.append(name)
    missing = sorted(set(manifest["required_entries"]) - set(names))
    package_diff = [rel for rel, sha in source_hashes.items()
                    if rel not in names or digest(archive.read(rel)) != sha]
    delivery_diff = [name for name in ["pyproject.toml", "uv.lock", "design_memo.pdf",
                                     "field_notes.pdf"]
                     if name not in names or archive.read(name) != (ROOT / name).read_bytes()]
    archive_check = {
        "path": str(ARCHIVE.relative_to(READINGS)),
        "sha256": digest(ARCHIVE.read_bytes()),
        "matches_manifest_sha256": digest(ARCHIVE.read_bytes()) == manifest["sha256"],
        "bytes": ARCHIVE.stat().st_size,
        "file_count": len(names),
        "matches_manifest_count": len(names) == manifest["file_count"],
        "crc_bad_entry": archive.testzip(),
        "forbidden_entries": forbidden,
        "missing_required_entries": missing,
        "package_source_differences": package_diff,
        "pdf_dependency_file_differences": delivery_diff,
    }

results = []
for p in sorted((ROOT / "runs/sim-final-20261029-rerun").glob("*.json")):
    obj = read_json(p)
    if "persona_id" in obj:
        results.append({"persona": obj["persona_id"], "category": obj["category"],
                        "success": obj["success"], "error": obj.get("error"),
                        "failed_checks": [c for c in obj["checks"] if not c["passed"]],
                        "judge_passed": obj["judge"]["passed"],
                        "sha256": digest(p.read_bytes())})
sim_counts = Counter(r["category"] for r in results)
sim_passes = Counter(r["category"] for r in results if r["success"])

test_xml = ET.parse(HERE / "deterministic.xml").getroot()
testcases = list(test_xml.iter("testcase"))
counts = Counter(t.attrib["classname"] for t in testcases)
failures = sum(t.find("failure") is not None or t.find("error") is not None for t in testcases)
project = tomllib.loads((ROOT / "pyproject.toml").read_text())
implemented = [ROOT / "cs329z_hw1/adapters.py", ROOT / "cs329z_hw1/compaction.py",
               *sorted((ROOT / "cs329z_hw1/pipelines").glob("*.py"))]
imports = set()
stubs = []
for p in implemented:
    tree = ast.parse(p.read_text())
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            imports.update(n.name.split(".")[0] for n in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module:
            imports.add(node.module.split(".")[0])
        elif isinstance(node, ast.Raise) and node.exc is not None:
            expr = node.exc.func if isinstance(node.exc, ast.Call) else node.exc
            if isinstance(expr, ast.Name) and expr.id == "NotImplementedError":
                stubs.append(f"{p.relative_to(ROOT)}:{node.lineno}")

data_source = read_json(ROOT / "data/source.json")
data_gz = ROOT / "data/emails.jsonl.gz"
evidence = {
    "audited_at": datetime.now(timezone(timedelta(hours=8))).isoformat(timespec="seconds"),
    "scope": "Local source/artifact inspection and fresh deterministic tests; no new model calls or platform access.",
    "review_python": sys.version,
    "platform": platform.platform(),
    "handout": {"version": "26.1.0", "pages": 26,
                "sha256": digest((ROOT / "cs329z_assignment1_harness.pdf").read_bytes())},
    "source": {"python_file_count": len(source_hashes), "sha256": source_hashes,
               "differences_from_final_simulation": source_diff,
               "new_sources_since_final_simulation": new_sources,
               "not_implemented_stubs_in_student_implementation": stubs,
               "imports_in_student_implementation": sorted(imports)},
    "deterministic": {"tests": len(testcases), "failures_or_errors": failures,
                      "deselected_live": 13, "by_file": dict(sorted(counts.items())),
                      "log": "deterministic.log", "junit": "deterministic.xml"},
    "live": {"current_test_count": 13, "collection": "live-collection.txt",
             "fresh_live_run": False, "complete_final_live_receipt_found": False,
             "historical_memory": read_json(ROOT / "runs/memory-live-20261027-final/result.json"),
             "model": "deepseek-v4-pro", "course_default_model_verified": False},
    "simulation": {"fresh_run": False, "directory": "runs/sim-final-20261029-rerun",
                   "total": len(results), "successes": sum(r["success"] for r in results),
                   "threshold": 16,
                   "by_category": {k: {"total": v, "successes": sim_passes[k]}
                                   for k, v in sorted(sim_counts.items())}, "rows": results},
    "archive": archive_check,
    "dependencies": {"declared": project["project"]["dependencies"],
                     "requires_python": project["project"]["requires-python"],
                     "uv_pip_check_observed": "27 packages checked; all compatible",
                     "uv_tree_locked_offline_observed": {"jsonschema": "4.26.0", "numpy": "2.5.3",
                                                       "openai": "3.22.1", "pytest": "9.1.1",
                                                       "python-dotenv": "1.2.3"}},
    "email_archive": {"compressed_bytes": data_gz.stat().st_size,
                      "compressed_sha256_matches_source_json": digest(data_gz.read_bytes()) == data_source["sha256"],
                      "expected_email_count": data_source["emails"]},
    "pdf_review": {"design_memo_pages": 2, "field_notes_pages": 1,
                   "rendered_and_visually_reviewed": True, "format": "Letter, unencrypted",
                   "provenance_gap": "field_notes contains agent-operated sessions; no new student-operated evidence found"},
    "submission": {"platform_checked": False, "external_receipt_found_in_local_materials": False,
                   "last_local_receipt": "runs/submission-receipt-20261030.md",
                   "last_status_review": "notes/hw1-submission-status-2026-10-31.md"},
    "new_compliance_finding": {
        "problem": "2 daily_digest", "handout_page": 8,
        "requirement": "Treat unknown like normal.",
        "observed": "Existing _representatives reclassifies unknown with _fallback_category; offline examples drop an unknown newsletter and promote an unknown deadline to urgent.",
        "probe": read_json(HERE / "digest-unknown-probe.json"),
        "source_modified": False,
    },
    "overall": "Not fully complete: daily_digest unknown handling conflicts with handout; student CLI provenance, final full live coverage, and external submission evidence remain unresolved.",
}
(HERE / "evidence.json").write_text(json.dumps(evidence, ensure_ascii=False, indent=2) + "\n")
print(json.dumps({"source_files": len(source_hashes), "source_differences": source_diff,
                  "deterministic_tests": len(testcases), "deterministic_failures": failures,
                  "simulation_successes": evidence["simulation"]["successes"],
                  "simulation_total": len(results), "archive": archive_check,
                  "simulation_by_category": evidence["simulation"]["by_category"]},
                 ensure_ascii=False, indent=2))
