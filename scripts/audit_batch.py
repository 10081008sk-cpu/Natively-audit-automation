#!/usr/bin/env python3
"""Bounded, resumable static inventory. Never claims semantic audit completion."""
from __future__ import annotations
import csv, hashlib, json, os, re
from datetime import datetime, timezone
from pathlib import Path

SOURCE = Path(os.environ.get("SOURCE_DIR", "source/natively-source/Natively Source Code"))
STATE = Path("state/audit_state.json")
REPORT = Path("reports/static_findings.json")
SUMMARY = Path("reports/LATEST_RUN.md")
INVENTORY_HISTORY = Path("state/inventory_history.json")
MANIFEST = Path("AUDIT/FILE_AUDIT_MANIFEST.csv")
TRACKER = Path("AUDIT/MASTER_AUDIT_TRACKER.md")
BATCH_SIZE = max(1, min(int(os.environ.get("BATCH_SIZE", "400")), 400))
SCANNER_VERSION = 1

RULES = [
    ("POSSIBLE_SECRET_LITERAL", re.compile(r"(?i)(api[_-]?key|client[_-]?secret|access[_-]?token|password)\s*[:=]\s*['\"][^'\"]{8,}['\"]")),
    ("DYNAMIC_CODE_EXECUTION", re.compile(r"\b(eval\s*\(|new\s+Function\s*\()")),
    ("SHELL_EXECUTION_API", re.compile(r"\b(exec|execSync|spawn|spawnSync)\s*\(")),
    ("UNSAFE_HTML_SINK", re.compile(r"dangerouslySetInnerHTML|innerHTML\s*=")),
    ("DISABLED_TLS_VALIDATION", re.compile(r"rejectUnauthorized\s*:\s*false|NODE_TLS_REJECT_UNAUTHORIZED\s*=\s*['\"]?0")),
]
SKIP_DIRS = {".git", "node_modules", "dist", "build", "coverage", ".next", ".vite"}
MAX_BYTES = 2 * 1024 * 1024


def load_json(path: Path, default):
    if path.exists():
        try:
            return json.loads(path.read_text(encoding="utf-8"))
        except Exception:
            raise SystemExit(f"Checkpoint/report JSON is invalid: {path}")
    return default


def scan_file(path: Path, rel: str, raw: bytes, digest: str, commit: str):
    entry = {
        "sha256": digest, "bytes": len(raw), "status": "STATIC_REVIEWED",
        "reviewed_at": datetime.now(timezone.utc).isoformat(),
        "source_commit": commit, "scanner_version": SCANNER_VERSION, "notes": []
    }
    if len(raw) > MAX_BYTES:
        entry["status"] = "BLOCKED_OVERSIZE"
        entry["notes"].append("Skipped content scan: file exceeds 2 MiB safety limit.")
        return entry, []
    try:
        content = raw.decode("utf-8")
    except UnicodeDecodeError:
        entry["status"] = "BLOCKED_NON_UTF8"
        entry["notes"].append("Binary or non-UTF-8 file; hash recorded, content not scanned.")
        return entry, []

    entry["lines"] = content.count("\n") + (1 if content else 0)
    items = []
    for rule, pattern in RULES:
        for match in pattern.finditer(content):
            line = content.count("\n", 0, match.start()) + 1
            items.append({
                "path": rel, "rule": rule, "line": line, "sha256": digest,
                "source_commit": commit, "triage": "UNVERIFIED_HEURISTIC"
            })
            if rule not in entry["notes"]:
                entry["notes"].append(rule)
    return entry, items


def write_tracker(files, records, commit, state, findings):
    counts = {}
    # Preserve completed file-review evidence across every inventory batch.
    # The evidence is valid only for the exact approved source commit and
    # current file SHA-256; changed files are deliberately returned to review.
    existing_audit = {}
    if MANIFEST.is_file():
        with MANIFEST.open(newline="", encoding="utf-8") as previous:
            for old_row in csv.DictReader(previous):
                rel = old_row.get("path", "")
                if rel:
                    existing_audit[rel] = old_row

    disposition_counts = {}
    MANIFEST.parent.mkdir(parents=True, exist_ok=True)
    with MANIFEST.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow([
            "source_commit", "path", "sha256", "bytes", "lines", "status", "reviewed_at", "notes",
            "audit_disposition", "audit_evidence", "audit_reason", "audit_reviewer",
            "audit_reviewed_at", "audit_source_commit", "audit_sha256"
        ])
        for p in files:
            rel = p.relative_to(SOURCE).as_posix()
            rec = records.get(rel, {})
            status = rec.get("status", "NOT_STARTED")
            counts[status] = counts.get(status, 0) + 1
            prior = existing_audit.get(rel, {})
            digest = rec.get("sha256", "")
            evidence_is_current = (
                prior.get("audit_source_commit") == commit
                and prior.get("audit_sha256") == digest
                and bool(prior.get("audit_disposition"))
                and bool(prior.get("audit_evidence"))
            )
            audit = prior if evidence_is_current else {}
            disposition = audit.get("audit_disposition", "")
            if disposition:
                disposition_counts[disposition] = disposition_counts.get(disposition, 0) + 1
            writer.writerow([
                commit, rel, digest, rec.get("bytes", ""),
                rec.get("lines", ""), status, rec.get("reviewed_at", ""),
                "; ".join(rec.get("notes", [])),
                disposition, audit.get("audit_evidence", ""), audit.get("audit_reason", ""),
                audit.get("audit_reviewer", ""), audit.get("audit_reviewed_at", ""),
                audit.get("audit_source_commit", ""), audit.get("audit_sha256", "")
            ])

    static_count = counts.get("STATIC_REVIEWED", 0)
    blocked_total = sum(v for k, v in counts.items() if k.startswith("BLOCKED"))
    pending = counts.get("PENDING_REVALIDATION", 0)
    not_started = counts.get("NOT_STARTED", 0)
    TRACKER.parent.mkdir(parents=True, exist_ok=True)
    lines = [
        "# Natively source-code audit — master tracker", "",
        "- Source repository: 10081008sk-cpu/Natively-source-code-",
        "- Branch: source-audit-NativelyTrial-1",
        f"- Source commit: {commit}",
        f"- Total inventory paths: {len(files)}",
        f"- Hash-verified inventory coverage: {static_count + blocked_total} / {len(files)}",
        f"- Last full inventory pass completed (UTC): {state.get('last_full_inventory_completed_at', 'not yet')}",
        f"- Current inventory pass type: {state.get('inventory_pass_type', 'INITIAL')}",
        f"- Current pass cursor: {state.get('next_index', 0)} / {len(files)} ({(100 * state.get('next_index', 0) / len(files)) if files else 100:.1f}%)",
        f"- Static-reviewed and hash-verified (cumulative status): {static_count}",
        f"- Blocked from text scanning and hash-verified: {blocked_total}",
        f"- Pending revalidation: {pending}",
        f"- Not started: {not_started}",
        f"- Last batch: {state.get('last_batch_start')}–{state.get('last_batch_end')}",
        f"- Last run (UTC): {state.get('last_run_at')}",
        f"- Current inventory pass complete: {state.get('inventory_complete')}",
        f"- Heuristic indicators: {len(findings.get('items', []))}",
        f"- Evidence-backed file dispositions: {sum(disposition_counts.values())}",
        f"- AI-reviewed files: {disposition_counts.get('AI_REVIEWED', 0)}",
        f"- Human-reviewed files: {disposition_counts.get('HUMAN_REVIEWED', 0)}",
        f"- Format-reviewed files: {disposition_counts.get('FORMAT_REVIEWED', 0)}", "",
        "## Status counts", ""
    ]
    lines.extend([f"- {k}: {v}" for k, v in sorted(counts.items())])
    lines.extend([
        "", "## Audit interpretation", "",
        "STATIC_REVIEWED means deterministic pattern scanning only; it is not semantic review.",
        "A carried-forward record is counted only after its current file SHA-256 matches the saved SHA-256.",
        "PENDING_REVALIDATION records are excluded from reviewed totals until their current hashes are checked.",
        "No file is automatically promoted to AI_REVIEWED, HUMAN_VERIFIED, or AUDITED.",
        "Binary and oversized files are hash-verified but need format-aware review.",
        "A completed inventory cycle does not mean the full source-code audit is complete.", ""
    ])
    TRACKER.write_text("\n".join(lines), encoding="utf-8")


def main():
    if not SOURCE.is_dir():
        raise SystemExit(f"Source directory missing: {SOURCE}")

    files = []
    for p in SOURCE.rglob("*"):
        if p.is_file() and not any(part in SKIP_DIRS for part in p.relative_to(SOURCE).parts):
            files.append(p)
    files.sort(key=lambda p: p.relative_to(SOURCE).as_posix().lower())

    commit = os.environ.get("SOURCE_COMMIT", "unknown")
    state = load_json(STATE, {"schema": 2, "source_commit": commit, "files": {}, "next_index": 0})
    current_commit = state.get("source_commit")
    inventory_history = load_json(INVENTORY_HISTORY, {})
    if inventory_history.get("source_commit") == commit:
        if not state.get("last_full_inventory_completed_at"):
            state["last_full_inventory_completed_at"] = inventory_history.get("last_full_inventory_completed_at")
        state["completed_inventory_cycles"] = max(
            int(state.get("completed_inventory_cycles", 0)),
            int(inventory_history.get("completed_inventory_cycles", 0))
        )
        if state.get("last_full_inventory_completed_at") and not state.get("inventory_complete"):
            state["inventory_pass_type"] = "REVALIDATION"
    records = dict(state.get("files", {}))

    history_dir = Path("state/history")
    if history_dir.exists():
        for history_path in sorted(history_dir.glob("checkpoint-*.json")):
            historical = load_json(history_path, {})
            history_commit = historical.get("source_commit")
            for rel, rec in historical.get("files", {}).items():
                if rel not in records:
                    inherited = dict(rec)
                    inherited_status = inherited.get("status", "")
                    if history_commit != commit and inherited_status in (
                        "STATIC_REVIEWED", "BLOCKED_NON_UTF8", "BLOCKED_OVERSIZE"
                    ):
                        inherited["previous_status"] = inherited_status
                        inherited["status"] = "PENDING_REVALIDATION"
                    records[rel] = inherited

    source_changed = current_commit not in (None, commit)
    if source_changed:
        prior_commits = list(state.get("source_commit_history", []))
        if current_commit not in prior_commits:
            prior_commits.append(current_commit)
        for rec in records.values():
            status = rec.get("status", "")
            if status in ("STATIC_REVIEWED", "BLOCKED_NON_UTF8", "BLOCKED_OVERSIZE"):
                rec["previous_status"] = status
                rec["status"] = "PENDING_REVALIDATION"
        state = {
            "schema": 2, "source_commit": commit, "source_commit_history": prior_commits,
            "files": records, "next_index": 0, "inventory_complete": False,
            "last_full_inventory_completed_at": None, "completed_inventory_cycles": 0,
            "inventory_pass_type": "INITIAL"
        }
    else:
        state["schema"] = 2
        state["files"] = records

    saved_index = int(state.get("next_index", 0))
    if state.get("last_full_inventory_completed_at") and not state.get("inventory_complete"):
        state["inventory_pass_type"] = "REVALIDATION"
    previous_cycle_complete = bool(state.get("inventory_complete")) and saved_index >= len(files)
    if previous_cycle_complete:
        state["last_full_inventory_completed_at"] = (
            state.get("last_full_inventory_completed_at") or state.get("last_run_at")
        )
        state["completed_inventory_cycles"] = max(1, int(state.get("completed_inventory_cycles", 0)))
        state["inventory_pass_type"] = "REVALIDATION"
    else:
        state.setdefault("inventory_pass_type", "INITIAL")
        state.setdefault("completed_inventory_cycles", 0)
    start = 0 if previous_cycle_complete else min(saved_index, len(files))
    batch = files[start:start + BATCH_SIZE]

    findings = load_json(REPORT, {"schema": 1, "source_commit": commit, "items": []})
    if findings.get("source_commit") != commit:
        findings = {"schema": 1, "source_commit": commit, "items": []}
    known = {(x.get("path"), x.get("rule"), x.get("sha256")) for x in findings.get("items", [])}

    processed = revalidated = rescanned = 0
    for path in batch:
        rel = path.relative_to(SOURCE).as_posix()
        raw = path.read_bytes()
        digest = hashlib.sha256(raw).hexdigest()
        old = records.get(rel, {})
        old_status = old.get("previous_status") or old.get("status")
        same_hash = old.get("sha256") == digest
        same_scanner = old.get("scanner_version", SCANNER_VERSION) == SCANNER_VERSION

        if same_hash and same_scanner and old_status in (
            "STATIC_REVIEWED", "BLOCKED_NON_UTF8", "BLOCKED_OVERSIZE"
        ):
            entry = dict(old)
            entry["status"] = old_status
            entry["source_commit"] = commit
            entry["scanner_version"] = SCANNER_VERSION
            entry["revalidated_at"] = datetime.now(timezone.utc).isoformat()
            entry.pop("previous_status", None)
            revalidated += 1
            new_items = []
        else:
            entry, new_items = scan_file(path, rel, raw, digest, commit)
            rescanned += 1

        records[rel] = entry
        for item in new_items:
            key = (item["path"], item["rule"], item["sha256"])
            if key not in known:
                findings["items"].append(item)
                known.add(key)
        processed += 1

    next_index = start + processed
    complete = next_index >= len(files)
    if complete:
        live = {p.relative_to(SOURCE).as_posix() for p in files}
        state["removed_since_last_inventory"] = sorted(set(records) - live)
        for old_path in state["removed_since_last_inventory"]:
            records.pop(old_path, None)

    counts = {}
    for p in files:
        rel = p.relative_to(SOURCE).as_posix()
        status = records.get(rel, {}).get("status", "NOT_STARTED")
        counts[status] = counts.get(status, 0) + 1

    run_at = datetime.now(timezone.utc).isoformat()
    if complete:
        state["completed_inventory_cycles"] = int(state.get("completed_inventory_cycles", 0)) + 1
        state["last_full_inventory_completed_at"] = run_at
        state["inventory_pass_type"] = "COMPLETE"
    elif previous_cycle_complete or state.get("inventory_pass_type") == "REVALIDATION":
        state["inventory_pass_type"] = "REVALIDATION"
    else:
        state["inventory_pass_type"] = "INITIAL"

    state.update({
        "source_commit": commit, "total_files": len(files), "next_index": next_index,
        "inventory_cycle_processed_count": next_index,
        "inventory_cycle_progress_percent": round((100 * next_index / len(files)), 1) if files else 100.0,
        "last_batch_start": start, "last_batch_end": next_index,
        "last_run_at": run_at,
        "inventory_complete": complete, "files": records,
        "static_reviewed_count": counts.get("STATIC_REVIEWED", 0),
        "blocked_count": sum(v for k, v in counts.items() if k.startswith("BLOCKED")),
        "pending_revalidation_count": counts.get("PENDING_REVALIDATION", 0),
        "not_started_count": counts.get("NOT_STARTED", 0),
        "semantic_audit_complete": False
    })

    STATE.parent.mkdir(parents=True, exist_ok=True)
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    STATE.write_text(json.dumps(state, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    if complete:
        INVENTORY_HISTORY.parent.mkdir(parents=True, exist_ok=True)
        INVENTORY_HISTORY.write_text(json.dumps({
            "schema": 1,
            "source_commit": commit,
            "last_full_inventory_completed_at": state["last_full_inventory_completed_at"],
            "completed_inventory_cycles": state["completed_inventory_cycles"]
        }, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    REPORT.write_text(json.dumps(findings, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    SUMMARY.write_text(
        "# Latest automated batch\n\n"
        f"- Source commit: {commit}\n- Files in source root: {len(files)}\n"
        f"- Hash-verified inventory coverage: {state['static_reviewed_count'] + state['blocked_count']}/{len(files)}\n"
        f"- Last full inventory pass completed (UTC): {state.get('last_full_inventory_completed_at', 'not yet')}\n"
        f"- Current inventory pass: {state.get('inventory_pass_type', 'INITIAL')} {next_index}/{len(files)} ({(100 * next_index / len(files)) if files else 100:.1f}%)\n"
        f"- Current pass complete: {complete}\n"
        f"- Batch processed: {processed} (indices {start}–{next_index})\n"
        f"- Hash revalidated and carried forward: {revalidated}\n"
        f"- Files rescanned: {rescanned}\n"
        f"- Static-reviewed and verified: {state['static_reviewed_count']}\n"
        f"- Blocked and hash-verified: {state['blocked_count']}\n"
        f"- Pending revalidation: {state['pending_revalidation_count']}\n"
        f"- Not started: {state['not_started_count']}\n"
        f"- Current inventory pass complete: {complete}\n"
        f"- Heuristic indicators recorded: {len(findings['items'])}\n\n"
        "**This is static scanning only, not a completed source-code audit. No file is marked AUDITED.**\n",
        encoding="utf-8"
    )
    write_tracker(files, records, commit, state, findings)
    print(
        f"source_commit={commit} total={len(files)} batch={processed} "
        f"range={start}:{next_index} inventory_complete={complete}"
    )
    print(
        f"revalidated={revalidated} rescanned={rescanned} "
        f"static_reviewed={state['static_reviewed_count']} "
        f"blocked={state['blocked_count']} pending={state['pending_revalidation_count']} "
        f"not_started={state['not_started_count']}"
    )


if __name__ == "__main__":
    main()
