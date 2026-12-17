#!/usr/bin/env python3
"""Build a complete, hash-bound navigation index for future Natively engineering work."""
from __future__ import annotations
import csv, json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "AUDIT/FILE_AUDIT_MANIFEST.csv"
LEDGER = ROOT / "reports/file_completion_ledger.json"
OUT = ROOT / "DEVELOPER_KNOWLEDGE_BASE/FILE_INDEX.csv"
SUMMARY = ROOT / "DEVELOPER_KNOWLEDGE_BASE/INDEX_SUMMARY.md"

FIELDS = [
    "source_commit", "path", "sha256", "bytes", "lines", "static_status",
    "audit_disposition", "audit_evidence", "file_completion_status",
    "file_completion_evidence", "human_verification_evidence",
    "audit_validation_evidence", "audit_signoff_evidence", "ledger_status",
    "ledger_evidence", "ledger_reason", "knowledge_record_status"
]

def main() -> None:
    if not MANIFEST.is_file() or not LEDGER.is_file():
        raise SystemExit("Required manifest or file completion ledger is missing; refusing to publish partial index.")
    with MANIFEST.open(newline="", encoding="utf-8") as f:
        manifest = list(csv.DictReader(f))
    ledger_data = json.loads(LEDGER.read_text(encoding="utf-8"))
    ledger = {item.get("path"): item for item in ledger_data.get("files", [])}
    paths = [row.get("path", "") for row in manifest]
    if not paths or len(paths) != len(set(paths)):
        raise SystemExit("Manifest is empty or contains duplicate paths; refusing to publish index.")
    if len(ledger) and not set(ledger).issubset(set(paths)):
        raise SystemExit("Ledger contains paths absent from manifest; reconcile before publishing index.")
    OUT.parent.mkdir(parents=True, exist_ok=True)
    records = []
    for row in sorted(manifest, key=lambda x: x.get("path", "").casefold()):
        item = ledger.get(row.get("path", ""), {})
        evidence = row.get("audit_evidence", "")
        complete_evidence = row.get("file_completion_evidence", "")
        status = item.get("status", row.get("file_completion_status", "PENDING"))
        records.append({
            "source_commit": row.get("source_commit", ""),
            "path": row.get("path", ""),
            "sha256": row.get("sha256", ""),
            "bytes": row.get("bytes", ""),
            "lines": row.get("lines", ""),
            "static_status": row.get("status", ""),
            "audit_disposition": row.get("audit_disposition", ""),
            "audit_evidence": evidence,
            "file_completion_status": row.get("file_completion_status", ""),
            "file_completion_evidence": complete_evidence,
            "human_verification_evidence": row.get("human_verification_evidence", ""),
            "audit_validation_evidence": row.get("audit_validation_evidence", ""),
            "audit_signoff_evidence": row.get("audit_signoff_evidence", ""),
            "ledger_status": status,
            "ledger_evidence": item.get("evidence", ""),
            "ledger_reason": item.get("reason", row.get("file_completion_reason", "")),
            "knowledge_record_status": "DETAILED_EVIDENCE_AVAILABLE" if evidence or item.get("evidence") else "INDEX_ONLY_NO_SEMANTIC_REVIEW"
        })
    with OUT.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(records)
    counts = {}
    for record in records:
        key = record["ledger_status"] or "UNSET"
        counts[key] = counts.get(key, 0) + 1
    commits = sorted({r["source_commit"] for r in records if r["source_commit"]})
    if len(commits) > 1:
        raise SystemExit("Manifest mixes source commits; refusing to publish a misleading single-baseline index.")
    lines = [
        "# Developer knowledge-base index summary", "",
        f"- Inventory paths indexed: {len(records)}",
        f"- Source commit(s): {', '.join(commits) if commits else 'NOT_RECORDED'}",
        f"- Detailed semantic evidence links: {sum(bool(r['audit_evidence'] or r['ledger_evidence']) for r in records)}",
        f"- Index-only records without semantic evidence: {sum(r['knowledge_record_status'] == 'INDEX_ONLY_NO_SEMANTIC_REVIEW' for r in records)}",
        "", "## File completion ledger statuses", ""
    ]
    lines.extend(f"- {key}: {value}" for key, value in sorted(counts.items()))
    lines += ["", "The CSV contains every manifest path. A row marked INDEX_ONLY is not a completed review. ",
              "Open the evidence path in the audit repository for detailed analysis; never infer safety from an empty evidence field.", ""]
    SUMMARY.write_text("\n".join(lines), encoding="utf-8")

if __name__ == "__main__":
    main()
