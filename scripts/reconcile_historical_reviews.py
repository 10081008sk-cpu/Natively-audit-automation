#!/usr/bin/env python3
"""Reconcile prior module reports as historical evidence without promoting stale reviews."""
from __future__ import annotations

import csv
import hashlib
import json
import re
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HISTORICAL = ROOT / "historical-reports"
MANIFEST = ROOT / "AUDIT/FILE_AUDIT_MANIFEST.csv"
REPORT_JSON = ROOT / "AUDIT/HISTORICAL_REVIEW_RECONCILIATION.json"
REPORT_MD = ROOT / "AUDIT/HISTORICAL_REVIEW_RECONCILIATION.md"
TRACKER = ROOT / "AUDIT/MASTER_AUDIT_TRACKER.md"
REPORT_FILES = [
    "MODULE_02A_ACTIVE_STT_PROVIDER_VERIFICATION.md",
    "MODULE_03_SETTINGS_AND_FEATURE_WIRING_AUDIT.md",
    "MODULE_03A_FINAL_REQUIREMENTS_VALIDATION_AND_INTEGRATION_AUDIT.md",
    "MODULE_04_WINDOW_SHORTCUT_SESSION_AUDIT.md",
    "MODULE_04A_INDEPENDENT_EVIDENCE_VERIFICATION.md",
    "MODULE_04B_LAZY_OVERLAY_LIFECYCLE_IMPACT.md",
    "MODULE_04C_INDEPENDENT_REQUIREMENTS_RECONCILIATION_AND_REPAIR_READINESS.md",
]


def digest(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def parse_hash_rows(content: str, manifest: dict) -> list[dict]:
    results = {}
    for line_no, line in enumerate(content.splitlines(), 1):
        if "|" not in line:
            continue
        cells = [cell.strip().strip(chr(96)).strip() for cell in line.strip().strip("|").split("|")]
        for index in range(len(cells) - 1):
            path = cells[index].replace("\\", "/").strip()
            sha = cells[index + 1].lower().strip()
            if not re.fullmatch(r"[0-9a-f]{64}", sha):
                continue
            if "/" not in path or len(path) > 240 or path.startswith(("/", "../")) or ".." in Path(path).parts:
                continue
            if not re.search(r"\.[A-Za-z0-9]{1,12}$", path):
                continue
            current = manifest.get(path)
            if current is None:
                status = "NOT_IN_CURRENT_MANIFEST"
                current_sha = ""
            else:
                current_sha = current.get("sha256", "")
                status = "HASH_MATCH_CURRENT_SOURCE" if current_sha == sha else "HASH_MISMATCH_STALE_EVIDENCE"
            results[(path, sha)] = {
                "path": path,
                "historical_sha256": sha,
                "current_sha256": current_sha,
                "status": status,
                "report_line": line_no,
            }
    return list(results.values())


def main() -> None:
    if not MANIFEST.is_file() or not HISTORICAL.is_dir():
        raise SystemExit("Current manifest or read-only historical report checkout is missing.")
    with MANIFEST.open(newline="", encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle))
    manifest = {row.get("path", ""): row for row in rows}
    reports = []
    all_hashes = []
    for name in REPORT_FILES:
        path = HISTORICAL / name
        if not path.is_file():
            reports.append({"name": name, "status": "MISSING", "historical_report_sha256": "", "file_hash_evidence_count": 0, "hash_matches": 0, "hash_mismatches": 0})
            continue
        content = path.read_text(encoding="utf-8", errors="replace")
        hashes = parse_hash_rows(content, manifest)
        source_commit_match = re.search(r"(?i)(?:source\s+commit|commit\s+sha|baseline\s+commit)\s*[:=| ]+([0-9a-f]{40})", content)
        matches = sum(1 for item in hashes if item["status"] == "HASH_MATCH_CURRENT_SOURCE")
        mismatches = sum(1 for item in hashes if item["status"] == "HASH_MISMATCH_STALE_EVIDENCE")
        reports.append({
            "name": name,
            "status": "AVAILABLE_HISTORICAL_ONLY",
            "historical_report_sha256": digest(path),
            "source_commit_claim": source_commit_match.group(1) if source_commit_match else "NOT_STATED",
            "file_hash_evidence_count": len(hashes),
            "hash_matches": matches,
            "hash_mismatches": mismatches,
            "not_in_current_manifest": sum(1 for item in hashes if item["status"] == "NOT_IN_CURRENT_MANIFEST"),
        })
        for item in hashes:
            item["historical_report"] = name
            all_hashes.append(item)

    import_report = HISTORICAL / "NATIVELY_IMPORT_REPORT.md"
    import_report_status = "FOUND" if import_report.is_file() else "NOT_FOUND_ON_HISTORICAL_MAIN"
    counts = {}
    for item in all_hashes:
        counts[item["status"]] = counts.get(item["status"], 0) + 1
    output = {
        "schema_version": 1,
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "current_source_commit": rows[0].get("source_commit", "") if rows else "",
        "historical_repository": "10081008sk-cpu/natively-private-work",
        "historical_branch": "main",
        "natively_import_report_status": import_report_status,
        "reports": reports,
        "file_hash_evidence_counts": counts,
        "file_hash_evidence": all_hashes,
        "rules": [
            "Historical reports are preserved as historical context, not silently promoted to current AI_REVIEWED or HUMAN_REVIEWED dispositions.",
            "Only exact per-file SHA-256 matches are identified as matching the current approved source snapshot.",
            "Reports without per-file hashes remain historical context and do not certify current source.",
            "NATIVELY_IMPORT_REPORT.md was not present in the historical repository main tree at this run.",
        ],
    }
    REPORT_JSON.write_text(json.dumps(output, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    lines = [
        "# Historical review evidence reconciliation",
        "",
        "- Historical repository: 10081008sk-cpu/natively-private-work (main)",
        "- Current source commit: " + output["current_source_commit"],
        "- NATIVELY_IMPORT_REPORT.md: " + import_report_status,
        "- Hash-matched historical file evidence: " + str(counts.get("HASH_MATCH_CURRENT_SOURCE", 0)),
        "- Hash-mismatched/stale historical evidence: " + str(counts.get("HASH_MISMATCH_STALE_EVIDENCE", 0)),
        "- Historical paths absent from current manifest: " + str(counts.get("NOT_IN_CURRENT_MANIFEST", 0)),
        "",
        "| Historical report | Report SHA-256 | File hashes | Current hash matches | Mismatches |",
        "|---|---|---:|---:|---:|",
    ]
    for item in reports:
        lines.append("| " + item["name"] + " | " + (item.get("historical_report_sha256") or "MISSING") + " | " + str(item.get("file_hash_evidence_count", 0)) + " | " + str(item.get("hash_matches", 0)) + " | " + str(item.get("hash_mismatches", 0)) + " |")
    lines += [
        "",
        "Historical reports are retained as context only. A hash match does not replace current semantic review, runtime verification, or review-area sign-off.",
        "",
    ]
    REPORT_MD.write_text("\n".join(lines), encoding="utf-8")
    if TRACKER.exists():
        base = TRACKER.read_text(encoding="utf-8").split("\n## Historical review evidence reconciliation\n", 1)[0]
        section = [
            "", "## Historical review evidence reconciliation", "",
            "- Historical reports available: " + str(sum(1 for item in reports if item["status"] == "AVAILABLE_HISTORICAL_ONLY")) + "/" + str(len(REPORT_FILES)),
            "- Hash-matched historical file evidence: " + str(counts.get("HASH_MATCH_CURRENT_SOURCE", 0)),
            "- Hash-mismatched/stale historical evidence: " + str(counts.get("HASH_MISMATCH_STALE_EVIDENCE", 0)),
            "- NATIVELY_IMPORT_REPORT.md: " + import_report_status,
            "- Historical evidence is not automatically promoted to current review dispositions.", "",
        ]
        TRACKER.write_text(base + "\n".join(section) + "\n", encoding="utf-8")
    print("historical_reports_available=" + str(sum(1 for item in reports if item["status"] == "AVAILABLE_HISTORICAL_ONLY")) + "/" + str(len(REPORT_FILES)) + " hash_matches=" + str(counts.get("HASH_MATCH_CURRENT_SOURCE", 0)) + " stale=" + str(counts.get("HASH_MISMATCH_STALE_EVIDENCE", 0)))


if __name__ == "__main__":
    main()
