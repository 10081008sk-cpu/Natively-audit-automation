#!/usr/bin/env python3
"""Incremental rule-based review of text files; never claims semantic audit completion."""
from __future__ import annotations

import csv
import hashlib
import json
import os
import re
from datetime import datetime, timezone
from pathlib import Path

SOURCE = Path(os.environ.get("SOURCE_DIR", "source/natively-source/Natively Source Code")).resolve()
MANIFEST = Path("AUDIT/FILE_AUDIT_MANIFEST.csv")
STATE = Path("state/deep_review_state.json")
REPORT = Path("reports/deep_static_findings.json")
HISTORY = Path("reports/deep_review_history.jsonl")
BATCH_SIZE = max(1, min(int(os.environ.get("DEEP_BATCH_SIZE", "100")), 200))
SCANNER_VERSION = 1
MAX_TEXT_BYTES = 5 * 1024 * 1024
SKIP_DIRS = {".git", "node_modules", "dist", "build", "coverage", ".next", ".vite"}

# These are triage signals, not proof of a vulnerability. Every result requires
# source-context and caller/callee review before it can become a confirmed finding.
RULES = [
    ("ELECTRON_NODE_INTEGRATION", "HIGH", re.compile(r"\bnodeIntegration\s*:\s*true\b", re.I)),
    ("ELECTRON_CONTEXT_ISOLATION_DISABLED", "HIGH", re.compile(r"\bcontextIsolation\s*:\s*false\b", re.I)),
    ("ELECTRON_WEB_SECURITY_DISABLED", "HIGH", re.compile(r"\bwebSecurity\s*:\s*false\b", re.I)),
    ("ELECTRON_INSECURE_CONTENT", "HIGH", re.compile(r"\ballowRunningInsecureContent\s*:\s*true\b", re.I)),
    ("ELECTRON_NAVIGATION_OR_WINDOW_OPEN", "MEDIUM", re.compile(r"\b(setWindowOpenHandler|will-navigate|new-window)\b")),
    ("IPC_HANDLER_OR_EVENT", "MEDIUM", re.compile(r"\bipcMain\.(handle|on|once)\s*\(")),
    ("IPC_RENDERER_CALL", "LOW", re.compile(r"\bipcRenderer\.(invoke|send|sendSync)\s*\(")),
    ("FILESYSTEM_WRITE_OR_DELETE", "MEDIUM", re.compile(r"\b(writeFile|writeFileSync|unlink|unlinkSync|rm|rmSync|rmdir|rmdirSync|createWriteStream)\s*\(")),
    ("FILESYSTEM_PATH_CONSTRUCTION", "LOW", re.compile(r"\b(path\.(resolve|join)|realpath|lstat|stat)\s*\(")),
    ("SHELL_OR_PROCESS_EXECUTION", "HIGH", re.compile(r"\b(exec|execSync|spawn|spawnSync|fork)\s*\(")),
    ("DYNAMIC_CODE_EXECUTION", "HIGH", re.compile(r"\b(eval\s*\(|new\s+Function\s*\()")),
    ("UNSAFE_HTML_SINK", "MEDIUM", re.compile(r"dangerouslySetInnerHTML|\binnerHTML\s*=")),
    ("TLS_VALIDATION_DISABLED", "HIGH", re.compile(r"rejectUnauthorized\s*:\s*false|NODE_TLS_REJECT_UNAUTHORIZED\s*=\s*['\"]?0", re.I)),
    ("NETWORK_REQUEST_OR_URL_FETCH", "LOW", re.compile(r"\b(fetch|axios\.(get|post|put|delete|request)|https?\.request)\s*\(")),
    ("CURL_OR_EXTERNAL_COMMAND", "MEDIUM", re.compile(r"\bcurl\b|\b(child_process|execa)\b")),
    ("POSSIBLE_CREDENTIAL_LITERAL", "HIGH", re.compile(r"(?i)(api[_-]?key|client[_-]?secret|access[_-]?token|password)\s*[:=]\s*['\"][^'\"]{8,}['\"]")),
    ("LICENSE_OR_PREMIUM_GATE", "MEDIUM", re.compile(r"(?i)\b(isPremium|premium|license|licence|activation|entitlement)\b")),
    ("SYMLINK_OPERATION", "MEDIUM", re.compile(r"\b(symlink|readlink|lstat)\s*\(")),
]
TEXT_SUFFIXES = {
    ".ts", ".tsx", ".js", ".jsx", ".mjs", ".cjs", ".json", ".jsonc", ".html",
    ".css", ".scss", ".less", ".md", ".mdx", ".txt", ".yml", ".yaml", ".toml",
    ".ini", ".conf", ".config", ".xml", ".svg", ".rs", ".py", ".sh", ".ps1",
    ".bat", ".cmd", ".sql", ".env", ".properties", ".gradle", ".java",
}


def now() -> str:
    return datetime.now(timezone.utc).isoformat()


def sha256_bytes(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def load_json(path: Path, default):
    if not path.exists():
        return default
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception as exc:
        raise SystemExit(f"Refusing to overwrite invalid checkpoint {path}: {type(exc).__name__}")


def main() -> None:
    if not SOURCE.is_dir():
        raise SystemExit(f"Source directory missing: {SOURCE}")
    if not MANIFEST.is_file():
        raise SystemExit(f"Required inventory manifest missing: {MANIFEST}")

    source_commit = os.environ.get("SOURCE_COMMIT", "unknown")
    with MANIFEST.open(newline="", encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle))

    eligible = []
    for row in rows:
        rel = row.get("path", "")
        if not rel or row.get("status") != "STATIC_REVIEWED":
            continue
        path = Path(rel)
        if path.is_absolute() or ".." in path.parts or any(part in SKIP_DIRS for part in path.parts):
            continue
        if path.suffix.lower() not in TEXT_SUFFIXES and path.name not in {".env", ".npmrc", ".gitignore"}:
            continue
        eligible.append(row)
    eligible.sort(key=lambda row: row["path"].lower())

    state = load_json(STATE, {
        "schema": 1, "source_commit": source_commit, "scanner_version": SCANNER_VERSION,
        "records": {}, "last_run_at": None,
    })
    records = dict(state.get("records", {}))

    # A record counts only when it belongs to a currently eligible path and
    # matches this exact source commit, manifest hash, on-disk hash and ruleset.
    def is_current_reviewed(row, record):
        expected = row.get("sha256", "")
        return (
            record.get("path") == row.get("path")
            and record.get("source_commit") == source_commit
            and record.get("expected_sha256") == expected
            and record.get("sha256") == expected
            and record.get("scanner_version") == SCANNER_VERSION
            and record.get("status") == "RULES_REVIEWED"
            and record.get("review_stage") == "RULE_BASED_STATIC_REVIEW"
        )

    eligible_by_path = {row["path"]: row for row in eligible}
    current_reviewed = {
        rel: records[rel]
        for rel, row in eligible_by_path.items()
        if rel in records and is_current_reviewed(row, records[rel])
    }
    queue = [row for row in eligible if row["path"] not in current_reviewed]
    batch = queue[:BATCH_SIZE]
    processed = 0
    for row in batch:
        rel = row["path"]
        raw_path = SOURCE / rel
        resolved = raw_path.resolve()
        record = {
            "path": rel, "source_commit": source_commit, "expected_sha256": row.get("sha256", ""),
            "scanner_version": SCANNER_VERSION, "reviewed_at": now(),
            "review_stage": "RULE_BASED_STATIC_REVIEW",
        }
        if raw_path.is_symlink():
            record.update(status="SYMLINK_REQUIRES_MANUAL_REVIEW", findings=[])
        elif not resolved.is_relative_to(SOURCE):
            record.update(status="PATH_ESCAPES_SOURCE", findings=[])
        elif not resolved.is_file():
            record.update(status="MISSING_OR_NOT_REGULAR_FILE", findings=[])
        else:
            try:
                raw = resolved.read_bytes()
            except OSError as exc:
                record.update(status="READ_ERROR", error_type=type(exc).__name__, findings=[])
            else:
                digest = sha256_bytes(raw)
                record["sha256"] = digest
                if digest != row.get("sha256"):
                    record.update(status="HASH_MISMATCH_REQUIRES_REINVENTORY", findings=[])
                elif len(raw) > MAX_TEXT_BYTES:
                    record.update(status="DEEP_REVIEW_BLOCKED_OVERSIZE", bytes=len(raw), findings=[])
                else:
                    try:
                        text = raw.decode("utf-8-sig")
                    except UnicodeDecodeError:
                        record.update(status="DEEP_REVIEW_BLOCKED_NON_UTF8", bytes=len(raw), findings=[])
                    else:
                        found = []
                        for line_no, line in enumerate(text.splitlines(), 1):
                            for rule, severity, pattern in RULES:
                                if pattern.search(line):
                                    found.append({
                                        "path": rel, "line": line_no, "rule": rule,
                                        "severity": severity, "triage": "UNVERIFIED_HEURISTIC",
                                        "sha256": digest, "source_commit": source_commit,
                                    })
                        record.update(
                            status="RULES_REVIEWED", bytes=len(raw),
                            line_count=len(text.splitlines()), findings=found,
                            heuristic_indicator_count=len(found),
                        )
        records[rel] = record
        processed += 1

    # Recompute from current eligible paths only; preserve historical records.
    current_reviewed = {
        rel: records[rel]
        for rel, row in eligible_by_path.items()
        if rel in records and is_current_reviewed(row, records[rel])
    }
    all_findings = []
    for rel, record in sorted(current_reviewed.items()):
        all_findings.extend(record.get("findings", []))

    state.update({
        "schema": 1, "source_commit": source_commit, "scanner_version": SCANNER_VERSION,
        "records": records, "eligible_text_files": len(eligible),
        "rules_reviewed_count": len(current_reviewed),
        "historical_or_stale_record_count": len(records) - len(current_reviewed),
        "pending_text_files": len(eligible) - len(current_reviewed),
        "last_batch_processed": processed, "last_run_at": now(),
        "stage_complete": len(eligible) == len(current_reviewed),
        "semantic_audit_complete": False,
        "current_eligible_reviewed_paths": sorted(current_reviewed),
    })
    all_findings.sort(key=lambda item: (item["path"].lower(), item["line"], item["rule"]))

    STATE.parent.mkdir(parents=True, exist_ok=True)
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    STATE.write_text(json.dumps(state, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    REPORT.write_text(json.dumps({
        "source_commit": source_commit, "scanner_version": SCANNER_VERSION,
        "eligible_text_files": len(eligible), "rules_reviewed_count": state["rules_reviewed_count"],
        "pending_text_files": state["pending_text_files"],
        "heuristic_indicator_count": len(all_findings), "semantic_audit_complete": False,
        "findings": all_findings,
    }, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    HISTORY.parent.mkdir(parents=True, exist_ok=True)
    with HISTORY.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps({
            "timestamp": state["last_run_at"], "source_commit": source_commit,
            "batch_processed": processed, "eligible_text_files": len(eligible),
            "rules_reviewed_count": state["rules_reviewed_count"],
            "pending_text_files": state["pending_text_files"],
            "heuristic_indicator_count": len(all_findings),
        }, sort_keys=True) + "\n")

    tracker = Path("AUDIT/MASTER_AUDIT_TRACKER.md")
    if tracker.exists():
        base = tracker.read_text(encoding="utf-8").split("\n## Incremental rule-based review\n", 1)[0]
        section = [
            "", "## Incremental rule-based review", "",
            f"- Eligible text files: {len(eligible)}",
            f"- Reviewed by version {SCANNER_VERSION} ruleset: {state['rules_reviewed_count']}",
            f"- Pending in this stage: {state['pending_text_files']}",
            f"- Heuristic indicators (unverified): {len(all_findings)}",
            f"- Last batch processed: {processed}",
            f"- Last run (UTC): {state['last_run_at']}",
            "- This is expanded deterministic pattern triage, not semantic review; no file is marked AUDITED.",
            "",
        ]
        tracker.write_text(base + "\n".join(section), encoding="utf-8")

    print(
        f"deep_rules_processed={processed} eligible={len(eligible)} "
        f"reviewed={state['rules_reviewed_count']} pending={state['pending_text_files']} "
        f"heuristic_indicators={len(all_findings)} stage_complete={state['stage_complete']}"
    )


if __name__ == "__main__":
    main()
