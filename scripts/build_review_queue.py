#!/usr/bin/env python3
"""Build a deterministic, hash-bound priority queue from the preserved file manifest."""
from __future__ import annotations

import csv
from collections import Counter
from pathlib import Path

MANIFEST = Path("AUDIT/FILE_AUDIT_MANIFEST.csv")
QUEUE = Path("AUDIT/REVIEW_QUEUE.csv")
SUMMARY = Path("AUDIT/REVIEW_QUEUE_SUMMARY.md")

def classify(path: str) -> tuple[str, str]:
    p = path.lower()
    if p == "electron/main.ts":
        return "P0", "Electron main process; completed report is retained and hash-checked"
    if any(token in p for token in (
        "electron/preload", "electron/ipchandlers", "electron/windowhelper",
        "electron/windowmanager", "browserwindow", "/ipc", "/window"
    )) or p.startswith("electron/"):
        return "P0", "Electron main/preload/IPC/BrowserWindow trust boundary"
    if any(t in p for t in ("audio", "stt", "speech", "sherpa", "whisper",
                            "microphone", "transcri", "recording", "screenshot",
                            "phonemirror")):
        return "P1", "Audio/STT/capture/screenshot lifecycle and privacy"
    if any(t in p for t in ("filesystem", "file-system", "path", "symlink",
                            "process", "child_process", "shell", "exec",
                            "download", "upload", "delete")):
        return "P1", "Filesystem/process/path validation and destructive operations"
    if any(t in p for t in ("network", "provider", "ollama", "openai", "gemini",
                            "groq", "claude", "fetch", "axios", "websocket",
                            "/http", "/https", "/ws", "/api")):
        return "P1", "Network/provider/SSRF/TLS/credential boundaries"
    if any(t in p for t in ("database", "/db", "sqlite", "prisma", "/sql",
                            "storage", "repository", "model")):
        return "P1", "Database/storage/data integrity and access control"
    if any(t in p for t in ("auth", "license", "entitlement", "premium", "trial",
                            "credential", "secret", "redact", "log", "telemetry",
                            "permission")):
        return "P2", "Authentication/licensing/secrets/logging/privacy"
    return "P3", "Remaining application, UI, configuration, build and test files"

def build_rows(rows: list[dict[str, str]]) -> list[dict[str, str]]:
    result = []
    for row in rows:
        priority, reason = classify(row.get("path", ""))
        disposition = row.get("audit_disposition", "")
        evidence = row.get("audit_evidence", "")
        same_commit = row.get("audit_source_commit") == row.get("source_commit")
        same_hash = row.get("audit_sha256") == row.get("sha256") and bool(row.get("sha256"))
        accepted = disposition in {"AI_REVIEWED", "HUMAN_REVIEWED", "FORMAT_REVIEWED", "EXCLUDED_WITH_REASON"}
        complete = bool(accepted and evidence and same_commit and same_hash)
        static_status = row.get("status", "")
        if complete:
            queue_priority = "DONE"
            review_status = disposition
            queue_reason = "Evidence-backed disposition matches current source commit and SHA-256"
        elif static_status != "STATIC_REVIEWED":
            if static_status.startswith("BLOCKED"):
                queue_priority = "FORMAT"
                review_status = "FORMAT_REVIEW_REQUIRED"
                queue_reason = "Not eligible for Gemini text review; routed to format-aware/deep-format inspection."
            else:
                queue_priority = "MANUAL"
                review_status = "MANUAL_DISPOSITION_REQUIRED"
                queue_reason = "Static scan status is not eligible for automated semantic review."
        else:
            queue_priority = priority
            review_status = "PENDING"
            queue_reason = reason
        result.append({
            "priority": queue_priority,
            "path": row.get("path", ""),
            "source_commit": row.get("source_commit", ""),
            "sha256": row.get("sha256", ""),
            "bytes": row.get("bytes", ""),
            "lines": row.get("lines", ""),
            "static_status": static_status,
            "audit_disposition": disposition,
            "audit_evidence": evidence,
            "review_status": review_status,
            "review_reason": queue_reason,
        })
    order = {"DONE": -1, "P0": 0, "P1": 1, "P2": 2, "P3": 3, "FORMAT": 4, "MANUAL": 5}
    return sorted(result, key=lambda x: (order[x["priority"]], x["path"].casefold()))

def main() -> None:
    if not MANIFEST.is_file():
        raise SystemExit(f"Manifest missing: {MANIFEST}")
    with MANIFEST.open(newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    previous = {}
    if QUEUE.is_file():
        with QUEUE.open(newline="", encoding="utf-8") as f:
            previous = {r.get("path"): r for r in csv.DictReader(f)}
    queue = build_rows(rows)
    # Carry attempt outcomes forward only when the immutable source hash is unchanged.
    for item in queue:
        old = previous.get(item["path"], {})
        if (item["static_status"] == "STATIC_REVIEWED" and item["priority"] != "DONE"
                and old.get("sha256") == item["sha256"]
                and old.get("review_status") in {"FAILED_RETRYABLE", "FAILED_PERMANENT"}):
            item["review_status"] = old["review_status"]
            item["review_reason"] = old.get("review_reason", "Prior semantic attempt failed; see semantic_review_state.json")
    fields = ["priority", "path", "source_commit", "sha256", "bytes", "lines",
              "static_status", "audit_disposition", "audit_evidence", "review_status",
              "review_reason"]
    QUEUE.parent.mkdir(parents=True, exist_ok=True)
    with QUEUE.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        writer.writerows(queue)
    counts = Counter(r["priority"] for r in queue)
    semantic_pending = sum(1 for r in queue if r["review_status"] in {"PENDING", "FAILED_RETRYABLE"})
    format_pending = sum(1 for r in queue if r["review_status"] == "FORMAT_REVIEW_REQUIRED")
    manual_pending = sum(1 for r in queue if r["review_status"] == "MANUAL_DISPOSITION_REQUIRED")
    pending = len(queue) - counts.get("DONE", 0)
    lines = [
        "# Natively priority review queue", "",
        "- Source baseline: e28476ffbeb21698f44a8eaa726e90ba803cc84d",
        f"- Manifest records queued: {len(queue)}",
        f"- Evidence-backed completed dispositions: {counts.get('DONE', 0)}",
        f"- Pending eligible semantic reviews: {semantic_pending}",
        f"- Routed to format-aware/deep-format review: {format_pending}",
        f"- Requiring manual disposition: {manual_pending}",
        f"- Total non-DONE dispositions: {pending}", "",
        "## Priority counts", "",
    ]
    lines.extend(f"- {k}: {counts.get(k, 0)}" for k in ("P0", "P1", "P2", "P3"))
    lines.extend([
        "", "## Priority meaning", "",
        "- P0: Electron main/preload/IPC/BrowserWindow trust boundary.",
        "- P1: Audio/STT, filesystem/process, network/providers, database/storage.",
        "- P2: Authentication, licensing, credentials, logging and privacy.",
        "- P3: Remaining application, UI, configuration, build and test files.",
        "", "Priority assignment is path-based triage only; it is not a code review or finding.",
        "A row becomes DONE only when an accepted disposition has an evidence reference and its recorded source commit and SHA-256 match the current manifest.",
        "This file is regenerated from the manifest after each controller batch; it never edits the source repository.", ""
    ])
    SUMMARY.write_text("\n".join(lines), encoding="utf-8")
    print(f"review_queue_rows={len(queue)} done={counts.get('DONE', 0)} semantic_pending={semantic_pending} format_pending={format_pending} manual_pending={manual_pending} priorities={dict(counts)}")

if __name__ == "__main__":
    main()
