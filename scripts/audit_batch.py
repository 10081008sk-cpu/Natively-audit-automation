#!/usr/bin/env python3
"""Bounded, resumable static inventory. Never claims semantic audit completion."""
from __future__ import annotations
import hashlib, json, os, re
from datetime import datetime, timezone
from pathlib import Path

SOURCE = Path(os.environ.get("SOURCE_DIR", "source/natively-source/Natively Source Code"))
STATE = Path("state/audit_state.json")
REPORT = Path("reports/static_findings.json")
SUMMARY = Path("reports/LATEST_RUN.md")
BATCH_SIZE = max(1, min(int(os.environ.get("BATCH_SIZE", "40")), 200))

# Indicators only. These are intentionally conservative heuristics, not proof of defects.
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
        try: return json.loads(path.read_text(encoding="utf-8"))
        except Exception: pass
    return default

def main():
    if not SOURCE.is_dir():
        raise SystemExit(f"Source directory missing: {SOURCE}")
    files = []
    for p in SOURCE.rglob("*"):
        if not p.is_file() or any(part in SKIP_DIRS for part in p.relative_to(SOURCE).parts):
            continue
        files.append(p)
    files.sort(key=lambda p: p.relative_to(SOURCE).as_posix().lower())

    state = load_json(STATE, {"schema": 1, "source_commit": os.environ.get("SOURCE_COMMIT", "unknown"), "files": {}, "next_index": 0})
    commit = os.environ.get("SOURCE_COMMIT", "unknown")
    if state.get("source_commit") != commit:
        # Keep historical hashes/statuses as a separate snapshot; never reuse status across changed source commits.
        state = {"schema": 1, "source_commit": commit, "files": {}, "next_index": 0}
    records = state.setdefault("files", {})
    previous_complete = bool(state.get("inventory_complete", False))
    saved_index = int(state.get("next_index", 0))
    start = 0 if previous_complete and saved_index >= len(files) else min(saved_index, len(files))
    batch = files[start:start+BATCH_SIZE]
    findings = load_json(REPORT, {"schema": 1, "source_commit": commit, "items": []})
    if findings.get("source_commit") != commit:
        findings = {"schema": 1, "source_commit": commit, "items": []}
    known = {(x["path"], x["rule"], x["sha256"]) for x in findings.get("items", [])}
    processed = 0
    for path in batch:
        rel = path.relative_to(SOURCE).as_posix()
        raw = path.read_bytes()
        digest = hashlib.sha256(raw).hexdigest()
        entry = {"sha256": digest, "bytes": len(raw), "status": "STATIC_REVIEWED", "reviewed_at": datetime.now(timezone.utc).isoformat(), "notes": []}
        if len(raw) > MAX_BYTES:
            entry["status"] = "BLOCKED_OVERSIZE"
            entry["notes"].append("Skipped content scan: file exceeds 2 MiB safety limit.")
        else:
            try: content = raw.decode("utf-8")
            except UnicodeDecodeError:
                entry["status"] = "BLOCKED_NON_UTF8"
                entry["notes"].append("Binary or non-UTF-8 file; hash recorded, content not scanned.")
            else:
                entry["lines"] = content.count("\n") + (1 if content else 0)
                for rule, pattern in RULES:
                    for match in pattern.finditer(content):
                        line = content.count("\n", 0, match.start()) + 1
                        item = {"path": rel, "rule": rule, "line": line, "sha256": digest, "triage": "UNVERIFIED_HEURISTIC"}
                        key = (rel, rule, digest)
                        if key not in known:
                            findings["items"].append(item); known.add(key)
                        if rule not in entry["notes"]: entry["notes"].append(rule)
        records[rel] = entry
        processed += 1

    next_index = start + processed
    complete = next_index >= len(files)
    state.update({"source_commit": commit, "total_files": len(files), "next_index": next_index,
                  "last_batch_start": start, "last_batch_end": next_index, "last_run_at": datetime.now(timezone.utc).isoformat(),
                  "inventory_complete": complete, "static_reviewed_count": sum(1 for x in records.values() if x["status"] == "STATIC_REVIEWED"),
                  "blocked_count": sum(1 for x in records.values() if x["status"].startswith("BLOCKED")),
                  "semantic_audit_complete": False})
    # Reconcile deleted/renamed paths on every full inventory cycle.
    if complete:
        live = {p.relative_to(SOURCE).as_posix() for p in files}
        state["removed_since_last_inventory"] = sorted(set(records) - live)
        for old in state["removed_since_last_inventory"]: records.pop(old, None)
    STATE.parent.mkdir(parents=True, exist_ok=True); REPORT.parent.mkdir(parents=True, exist_ok=True)
    STATE.write_text(json.dumps(state, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    REPORT.write_text(json.dumps(findings, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    SUMMARY.write_text(
        "# Latest automated batch\n\n"
        f"- Source commit: `{commit}`\n- Files in source root: {len(files)}\n"
        f"- Batch processed: {processed} (indices {start}–{next_index})\n"
        f"- Static-reviewed files recorded: {state['static_reviewed_count']}\n"
        f"- Blocked files: {state['blocked_count']}\n"
        f"- Inventory cycle complete: {complete}\n"
        f"- Heuristic indicators recorded: {len(findings['items'])}\n\n"
        "**This is static scanning only, not a completed source-code audit. No file is marked AUDITED.**\n",
        encoding="utf-8")
    print(f"source_commit={commit} total={len(files)} batch={processed} range={start}:{next_index} inventory_complete={complete}")
    print(f"static_reviewed={state['static_reviewed_count']} blocked={state['blocked_count']} heuristic_indicators={len(findings['items'])}")
if __name__ == "__main__": main()
