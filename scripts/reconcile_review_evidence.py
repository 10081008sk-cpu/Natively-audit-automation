#!/usr/bin/env python3
"""Reconcile file-level review evidence after semantic batches; never edits source checkout."""
from __future__ import annotations

import csv
import json
import re
import subprocess
import sys
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "AUDIT/FILE_AUDIT_MANIFEST.csv"
STATE = ROOT / "state/semantic_review_state.json"
METRICS = ROOT / "reports/semantic_review_metrics.json"
REPORT = ROOT / "reports/review_reconciliation.json"
TRACKER = ROOT / "AUDIT/MASTER_AUDIT_TRACKER.md"
COMMIT = __import__("os").environ.get("SOURCE_COMMIT", "")


def read_evidence(row: dict[str, str]) -> tuple[bool, str, str]:
    evidence = (row.get("audit_evidence") or "").strip()
    if not evidence:
        return False, "missing evidence path", ""
    candidate = (ROOT / evidence).resolve()
    if not candidate.is_relative_to(ROOT) or not candidate.is_file():
        return False, "evidence file missing or path escapes automation repository", ""
    content = candidate.read_text(encoding="utf-8", errors="replace")
    expected_commit = row.get("audit_source_commit", "")
    expected_hash = row.get("audit_sha256", "")
    if expected_commit != COMMIT or row.get("source_commit") != COMMIT:
        return False, "source commit does not match pinned source", content
    if not expected_hash or expected_hash != row.get("sha256"):
        return False, "evidence SHA-256 does not match manifest SHA-256", content
    if expected_commit not in content or expected_hash not in content or row.get("path", "") not in content:
        return False, "evidence content does not identify this path, commit and SHA-256", content
    if row.get("audit_disposition") == "AI_REVIEWED":
        if not (("Gemini " in content and "Status: COMPLETE" in content)
                or ("Disposition:** `AI_REVIEWED`" in content)
                or ("Disposition: `AI_REVIEWED`" in content)):
            return False, "AI review report is not marked complete", content
    return True, "evidence and source identity verified", content


def main() -> None:
    if not COMMIT:
        raise SystemExit("SOURCE_COMMIT is required for evidence reconciliation.")
    with MANIFEST.open(newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        rows = list(reader)
        fields = reader.fieldnames or []
    state = json.loads(STATE.read_text(encoding="utf-8")) if STATE.is_file() else {}
    if state.get("source_commit") != COMMIT:
        raise SystemExit("Semantic checkpoint commit mismatch; refusing reconciliation.")

    checked = []
    for row in rows:
        if row.get("audit_disposition") not in {"AI_REVIEWED", "HUMAN_REVIEWED", "FORMAT_REVIEWED", "EXCLUDED_WITH_REASON"}:
            continue
        ok, reason, content = read_evidence(row)
        checked.append({"path": row.get("path", ""), "disposition": row.get("audit_disposition", ""),
                        "valid": ok, "reason": reason})
    valid = [item for item in checked if item["valid"]]
    valid_ai = [item for item in valid if item["disposition"] == "AI_REVIEWED"]
    gemini_paths = set()
    legacy_ai_paths = set()
    for item in valid_ai:
        row = next(r for r in rows if r.get("path") == item["path"])
        content = (ROOT / row["audit_evidence"]).read_text(encoding="utf-8", errors="replace")
        if re.search(r"Model: Gemini\\b", content):
            gemini_paths.add(item["path"])
        else:
            legacy_ai_paths.add(item["path"])

    completed = set(state.get("completed", []))
    if not gemini_paths.issubset(completed):
        missing = sorted(gemini_paths - completed)
        raise SystemExit("Verified Gemini evidence is missing from semantic state: " + ", ".join(missing))
    state_count = len(completed)
    if state_count != len(gemini_paths):
        # Keep separate counters; do not rewrite the historical Gemini checkpoint.
        state_mismatch = sorted(completed ^ gemini_paths)
    else:
        state_mismatch = []

    result = {
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "source_commit": COMMIT,
        "manifest_paths": len(rows),
        "evidence_backed_file_reviews": len(valid),
        "ai_file_reviews": len(valid_ai),
        "gemini_semantic_reviews": len(gemini_paths),
        "historical_non_gemini_ai_reviews": len(legacy_ai_paths),
        "invalid_evidence_records": len(checked) - len(valid),
        "semantic_state_completed": state_count,
        "semantic_state_mismatches": state_mismatch,
        "records": checked,
        "interpretation": "AI semantic review completion is distinct from full audit-area sign-off and runtime/human validation."
    }
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")

    # Regenerate the queue only after Gemini has updated the manifest.
    subprocess.run([sys.executable, str(ROOT / "scripts/build_review_queue.py")], cwd=ROOT, check=True)

    if TRACKER.is_file():
        text = TRACKER.read_text(encoding="utf-8")
        replacements = {
            r"(?m)^- Evidence-backed file dispositions: .*?$": f"- Evidence-backed file dispositions: {len(valid)}",
            r"(?m)^- AI-reviewed files: .*?$": f"- AI-reviewed files: {len(valid_ai)}",
            r"(?m)^- Human-reviewed files: .*?$": f"- Human-reviewed files: {sum(x['disposition'] == 'HUMAN_REVIEWED' for x in valid)}",
            r"(?m)^- Format-reviewed files: .*?$": f"- Format-reviewed files: {sum(x['disposition'] == 'FORMAT_REVIEWED' for x in valid)}",
        }
        for pattern, replacement in replacements.items():
            text = re.sub(pattern, replacement, text)
        marker = "\n## Reconciled file-review counts\n"
        if marker in text:
            text = text.split(marker, 1)[0]
        text += marker + "\n" + "\n".join([
            f"- Evidence-backed file reviews: {len(valid)}",
            f"- AI-reviewed files with valid evidence: {len(valid_ai)}",
            f"- Gemini semantic reviews: {len(gemini_paths)}",
            f"- Preserved historical non-Gemini AI reviews: {len(legacy_ai_paths)}",
            f"- Invalid evidence records: {len(checked) - len(valid)}",
            f"- Semantic checkpoint completed count: {state_count}",
            "- Gemini review completion is not human sign-off, runtime validation, or full audit-area certification.",
            f"- Reconciliation timestamp (UTC): {result['generated_at_utc']}", ""
        ])
        TRACKER.write_text(text, encoding="utf-8")

    metrics = json.loads(METRICS.read_text(encoding="utf-8")) if METRICS.is_file() else {}
    metrics["reconciled_at_utc"] = result["generated_at_utc"]
    metrics["reconciled_ai_file_reviews"] = len(valid_ai)
    metrics["reconciled_gemini_semantic_reviews"] = len(gemini_paths)
    metrics["preserved_historical_non_gemini_ai_reviews"] = len(legacy_ai_paths)
    metrics["reconciled_evidence_backed_file_reviews"] = len(valid)
    metrics["semantic_state_completed"] = state_count
    metrics["semantic_state_mismatch_count"] = len(state_mismatch)
    METRICS.write_text(json.dumps(metrics, indent=2, sort_keys=True) + "\n", encoding="utf-8")

    print("RECONCILIATION",
          f"evidence_backed={len(valid)} ai_reviewed={len(valid_ai)}",
          f"gemini={len(gemini_paths)} historical_non_gemini={len(legacy_ai_paths)}",
          f"invalid={len(checked)-len(valid)} semantic_state={state_count}",
          f"state_mismatches={len(state_mismatch)}")


if __name__ == "__main__":
    main()
