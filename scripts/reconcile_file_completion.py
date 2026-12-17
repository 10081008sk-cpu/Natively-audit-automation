#!/usr/bin/env python3
"""Build a hash-bound per-file completion ledger without changing the source checkout."""
from __future__ import annotations
import csv, hashlib, json, os, re
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "AUDIT/FILE_AUDIT_MANIFEST.csv"
OUT = ROOT / "reports/file_completion_ledger.json"
TRACKER = ROOT / "AUDIT/MASTER_AUDIT_TRACKER.md"
COMMIT = os.environ.get("SOURCE_COMMIT", "")

EXTRA_FIELDS = [
    "file_completion_status", "file_completion_evidence", "file_completion_reason",
    "user_acceptance_evidence", "human_verification_evidence", "audit_validation_evidence", "audit_signoff_evidence",
]

def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()

def structured_review(content: str) -> dict:
    marker = "## Structured review\n"
    if marker not in content:
        return {}
    try:
        return json.loads(content.split(marker, 1)[1].strip())
    except (ValueError, TypeError):
        return {}

def ranges_cover_file(review: dict, line_count: int) -> bool:
    ranges = review.get("reviewed_line_ranges")
    if not isinstance(ranges, list) or not ranges or line_count < 1:
        return False
    intervals = []
    for item in ranges:
        if not isinstance(item, dict):
            return False
        span = str(item.get("source_lines", ""))
        match = re.fullmatch(r"(\d+)-(\d+)", span)
        if not match:
            return False
        start, end = map(int, match.groups())
        if start < 1 or end < start or end > line_count:
            return False
        intervals.append((start, end))
    intervals.sort()
    cursor = 1
    for start, end in intervals:
        if start > cursor:
            return False
        cursor = max(cursor, end + 1)
    return cursor > line_count

def legacy_review_covers_file(content: str, line_count: int) -> bool:
    normalized = content.lower()
    patterns = [r"all\s+([\d,]+)\s+source lines[^.]{0,180}(?:read in sequential ranges|read sequentially)",
                r"complete sequential read of all\s+([\d,]+)\s+lines"]
    full_read = any(int(m.group(1).replace(',', '')) == line_count
                    for pattern in patterns for m in re.finditer(pattern, normalized))
    cross_file_trace = 'trac' in normalized and ('cross-file' in normalized or 'call-path' in normalized or 'active consumers' in normalized)
    return full_read and cross_file_trace

def valid_evidence(row: dict, commit: str) -> tuple[bool, str, str, dict]:
    evidence = (row.get("audit_evidence") or "").strip()
    if not evidence:
        return False, "No review evidence path is recorded.", "", {}
    path = (ROOT / evidence.split("#", 1)[0]).resolve()
    if not path.is_relative_to(ROOT) or not path.is_file():
        return False, "Evidence file is missing or outside automation repository.", "", {}
    content = path.read_text(encoding="utf-8", errors="replace")
    expected_hash = (row.get("sha256") or "").strip()
    if row.get("source_commit") != commit or row.get("audit_source_commit") != commit:
        return False, "Source commit does not match the pinned audit baseline.", evidence, {}
    if not expected_hash or row.get("audit_sha256") != expected_hash:
        return False, "Evidence SHA-256 does not match the manifest file hash.", evidence, {}
    if expected_hash not in content or commit not in content or row.get("path", "") not in content:
        return False, "Evidence content does not bind this path, commit and SHA-256.", evidence, {}
    if "Status: COMPLETE" not in content and "Disposition:** `AI_REVIEWED`" not in content and "Disposition: `AI_REVIEWED`" not in content:
        return False, "Review evidence does not explicitly state COMPLETE.", evidence, {}
    return True, "Hash-bound review evidence verified.", evidence, structured_review(content)

def main() -> None:
    if not COMMIT:
        raise SystemExit("SOURCE_COMMIT is required.")
    with MANIFEST.open(newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        fields = list(reader.fieldnames or [])
        rows = list(reader)
    for field in EXTRA_FIELDS:
        if field not in fields:
            fields.append(field)

    counts = {"STATIC_REVIEWED": 0, "AI_REVIEWED": 0, "FILE_REVIEW_COMPLETE": 0,
              "USER_ACCEPTED": 0, "HUMAN_VERIFIED": 0, "AUDITED": 0, "PENDING_OR_BLOCKED": 0,
              "INVALID_EVIDENCE": 0}
    records = []
    for row in rows:
        if row.get("source_commit") != COMMIT:
            row["file_completion_status"] = "PENDING"
            row["file_completion_reason"] = "Manifest row is not bound to pinned source commit."
            counts["PENDING_OR_BLOCKED"] += 1
            continue
        static = row.get("status") == "STATIC_REVIEWED"
        if static:
            counts["STATIC_REVIEWED"] += 1
        disposition = (row.get("audit_disposition") or "").strip()
        status = "PENDING"
        reason = "No complete hash-bound semantic review evidence."
        evidence = ""
        review = {}
        if disposition in {"AI_REVIEWED", "HUMAN_REVIEWED", "FORMAT_REVIEWED", "EXCLUDED_WITH_REASON", "FILE_REVIEW_COMPLETE", "HUMAN_VERIFIED", "AUDITED"}:
            ok, why, evidence, review = valid_evidence(row, COMMIT)
            if ok:
                status = "AI_REVIEWED" if disposition == "AI_REVIEWED" else disposition
                reason = why
                if status == "AI_REVIEWED":
                    counts["AI_REVIEWED"] += 1
                    deps = review.get("dependencies_and_callers")
                    deps_ok = ((isinstance(deps, dict) and "dependencies" in deps and "callers" in deps) or isinstance(deps, list))
                    required = ("summary", "responsibilities", "execution_flows", "findings",
                                "positive_controls", "unresolved_questions", "validation_not_run")
                    structure_ok = all(k in review for k in required)
                    lines = int(row.get("lines") or 0)
                    complete_ranges = ranges_cover_file(review, lines)
                    legacy_complete = not review and legacy_review_covers_file(
                        (ROOT / evidence.split("#", 1)[0]).read_text(encoding="utf-8", errors="replace"), lines
                    )
                    if (deps_ok and structure_ok and complete_ranges) or legacy_complete:
                        status = "FILE_REVIEW_COMPLETE"
                        reason = ("Preserved historical review explicitly documents a complete sequential read of every source line and cross-file tracing; runtime/human sign-off remains separate." if legacy_complete else "Complete source review, structured dependency/caller assessment, and contiguous line coverage verified; runtime/human sign-off remains separate.")
                        counts["FILE_REVIEW_COMPLETE"] += 1
                    else:
                        missing = []
                        if not deps_ok: missing.append("structured dependencies_and_callers")
                        if not structure_ok: missing.append("required structured review sections")
                        if not complete_ranges: missing.append("contiguous full-file line coverage")
                        reason = "AI_REVIEWED only; FILE_REVIEW_COMPLETE requirements missing: " + ", ".join(missing)
            else:
                status = "INVALID_EVIDENCE"
                reason = why
                counts["INVALID_EVIDENCE"] += 1
        if status not in {"AI_REVIEWED", "FILE_REVIEW_COMPLETE", "HUMAN_VERIFIED", "AUDITED"}:
            counts["PENDING_OR_BLOCKED"] += 1
        row["file_completion_status"] = status
        row["file_completion_evidence"] = evidence
        row["file_completion_reason"] = reason
        # User acceptance is tracked separately and never upgrades audit status.
        if row.get("user_acceptance_evidence", "").strip():
            counts["USER_ACCEPTED"] += 1
        # Never auto-promote human/final states. Require explicit evidence fields and an existing human disposition.
        if disposition == "HUMAN_VERIFIED" and row.get("human_verification_evidence", "").strip():
            counts["HUMAN_VERIFIED"] += 1
        if disposition == "AUDITED" and all(row.get(k, "").strip() for k in
                ("human_verification_evidence", "audit_validation_evidence", "audit_signoff_evidence")):
            counts["AUDITED"] += 1
        records.append({"path": row.get("path", ""), "status": status,
                        "source_commit": row.get("source_commit", ""),
                        "sha256": row.get("sha256", ""), "evidence": evidence,
                        "reason": reason})

    with MANIFEST.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)
    result = {"schema_version": 1, "source_commit": COMMIT,
              "generated_at_utc": datetime.now(timezone.utc).isoformat(),
              "counts": counts, "files": records,
              "rules": [
                  "AI_REVIEWED means a complete hash-bound automated semantic review exists.",
                  "FILE_REVIEW_COMPLETE additionally requires structured dependencies and callers plus contiguous reviewed line coverage.",
                  "USER_ACCEPTED records user acceptance of the automated report only; it does not imply independent human verification.",
                  "HUMAN_VERIFIED and AUDITED are never assigned automatically.",
                  "AUDITED requires explicit human verification, validation and sign-off evidence.",
                  "Static scans, metadata inspection and AI review alone do not constitute final audit sign-off."
              ]}
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    if TRACKER.is_file():
        text = TRACKER.read_text(encoding="utf-8")
        marker = "\n## Per-file completion ledger\n"
        if marker in text:
            text = text.split(marker, 1)[0]
        section = [
            marker, "",
            "- STATIC_REVIEWED: " + str(counts["STATIC_REVIEWED"]),
            "- AI_REVIEWED with verified evidence: " + str(counts["AI_REVIEWED"]),
            "- FILE_REVIEW_COMPLETE: " + str(counts["FILE_REVIEW_COMPLETE"]),
            "- USER_ACCEPTED: " + str(counts["USER_ACCEPTED"]),
            "- HUMAN_VERIFIED: " + str(counts["HUMAN_VERIFIED"]),
            "- AUDITED: " + str(counts["AUDITED"]),
            "- Invalid evidence records: " + str(counts["INVALID_EVIDENCE"]),
            "- Pending or blocked: " + str(counts["PENDING_OR_BLOCKED"]),
            "- Per-file ledger: reports/file_completion_ledger.json",
            "- FILE_REVIEW_COMPLETE is not equivalent to AUDITED; human validation and sign-off remain separate.", ""
        ]
        TRACKER.write_text(text + "\n".join(section), encoding="utf-8")
    print("FILE_COMPLETION_LEDGER " + json.dumps(counts, sort_keys=True))

if __name__ == "__main__":
    main()
