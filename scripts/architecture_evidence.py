#!/usr/bin/env python3
"""Build a resumable, heuristic architecture evidence map; never claims semantic audit completion."""
from __future__ import annotations

import csv
import hashlib
import json
import os
import re
from datetime import datetime, timezone
from pathlib import Path, PurePosixPath

SOURCE = Path(os.environ.get("SOURCE_DIR", "source/natively-source/Natively Source Code")).resolve()
MANIFEST = Path("AUDIT/FILE_AUDIT_MANIFEST.csv")
STATE = Path("state/architecture_evidence_state.json")
JSON_REPORT = Path("reports/architecture_evidence.json")
MD_REPORT = Path("reports/ARCHITECTURE_EVIDENCE.md")
TRACKER = Path("AUDIT/MASTER_AUDIT_TRACKER.md")
SOURCE_COMMIT = os.environ.get("SOURCE_COMMIT", "unknown")
BATCH_SIZE = max(1, min(int(os.environ.get("ARCHITECTURE_BATCH_SIZE", "150")), 300))
SCANNER_VERSION = 1
MAX_BYTES = 5 * 1024 * 1024
SKIP_DIRS = {".git", "node_modules", "dist", "build", "coverage", ".next", ".vite"}
TEXT_SUFFIXES = {
    ".ts", ".tsx", ".js", ".jsx", ".mjs", ".cjs", ".json", ".jsonc", ".html",
    ".css", ".scss", ".less", ".md", ".mdx", ".txt", ".yml", ".yaml", ".toml",
    ".ini", ".conf", ".config", ".xml", ".svg", ".rs", ".py", ".sh", ".ps1",
    ".bat", ".cmd", ".sql", ".env", ".properties", ".gradle", ".java",
}

JS_IMPORT_RE = re.compile(
    r"""(?:\bimport\s+(?:[^'"]+?\s+from\s+)?|\bexport\s+[^'"]+?\s+from\s+)['"]([^'"]+)['"]"""
    r"""|\brequire\s*\(\s*['"]([^'"]+)['"]\s*\)"""
)
PY_IMPORT_RE = re.compile(r"^\s*(?:from\s+([\w.]+)\s+import|import\s+([\w.]+))")
RUST_IMPORT_RE = re.compile(r"^\s*(?:pub(?:\([^)]*\))?\s+)?(?:use|mod)\s+([^;]+)")
IPC_RE = re.compile(r"""\b(ipcMain\.(?:handle|on|once)|ipcRenderer\.(?:invoke|send|sendSync))\s*\(\s*['"]([^'"]+)['"]""")
CALL_RE = re.compile(r"\b([A-Za-z_$][\w$]*)\s*\(")
SYMBOL_PATTERNS = [
    ("function", re.compile(r"^\s*(?:export\s+)?(?:default\s+)?(?:async\s+)?function\s+([A-Za-z_$][\w$]*)")),
    ("class", re.compile(r"^\s*(?:export\s+)?(?:default\s+)?class\s+([A-Za-z_$][\w$]*)")),
    ("interface", re.compile(r"^\s*(?:export\s+)?interface\s+([A-Za-z_$][\w$]*)")),
    ("type", re.compile(r"^\s*(?:export\s+)?type\s+([A-Za-z_$][\w$]*)")),
    ("enum", re.compile(r"^\s*(?:export\s+)?enum\s+([A-Za-z_$][\w$]*)")),
    ("function", re.compile(r"^\s*(?:export\s+)?(?:const|let|var)\s+([A-Za-z_$][\w$]*)\s*=\s*(?:async\s*)?(?:\([^)]*\)|[A-Za-z_$][\w$]*)\s*=>")),
    ("function", re.compile(r"^\s*(?:pub(?:\([^)]*\))?\s+)?(?:async\s+)?fn\s+([A-Za-z_]\w*)")),
    ("function", re.compile(r"^\s*(?:async\s+)?def\s+([A-Za-z_]\w*)")),
]
IGNORED_CALLS = {
    "if", "for", "while", "switch", "catch", "function", "return", "new", "typeof",
    "require", "import", "super", "constructor", "console", "String", "Number",
    "Boolean", "Array", "Object", "Promise", "Error", "Date", "JSON", "Math",
}
MARKERS = {
    "electron": re.compile(r"\b(BrowserWindow|contextBridge|ipcMain|ipcRenderer|webContents)\b"),
    "filesystem": re.compile(r"\b(fs|readFile|writeFile|unlink|rmSync|createWriteStream)\b"),
    "process_execution": re.compile(r"\b(child_process|execSync|spawnSync|execFile|spawn)\b"),
    "network": re.compile(r"\b(fetch|axios|https?\.request|WebSocket)\b"),
    "security_boundary": re.compile(r"\b(nodeIntegration|contextIsolation|webSecurity|sandbox|senderFrame)\b"),
    "path_handling": re.compile(r"\b(path\.(?:resolve|join)|realpath|symlink|readlink)\b"),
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


def parse_file(rel: str, raw: bytes, digest: str) -> dict:
    if len(raw) > MAX_BYTES:
        return {"path": rel, "sha256": digest, "status": "MAPPING_BLOCKED_OVERSIZE"}
    try:
        content = raw.decode("utf-8-sig")
    except UnicodeDecodeError:
        return {"path": rel, "sha256": digest, "status": "MAPPING_BLOCKED_NON_UTF8"}

    imports = []
    symbols = []
    calls = set()
    ipc = []
    markers = []
    for line_no, line in enumerate(content.splitlines(), 1):
        suffix = Path(rel).suffix.lower()
        if suffix in {".ts", ".tsx", ".js", ".jsx", ".mjs", ".cjs"}:
            for match in JS_IMPORT_RE.finditer(line):
                spec = match.group(1) or match.group(2)
                if spec:
                    imports.append({"specifier": spec, "line": line_no})
        elif suffix == ".py":
            match = PY_IMPORT_RE.search(line)
            if match:
                imports.append({"specifier": match.group(1) or match.group(2), "line": line_no})
        elif suffix == ".rs":
            match = RUST_IMPORT_RE.search(line)
            if match:
                imports.append({"specifier": match.group(1).strip(), "line": line_no})

        for kind, pattern in SYMBOL_PATTERNS:
            match = pattern.search(line)
            if match:
                symbols.append({"name": match.group(1), "kind": kind, "line": line_no})
                break

        for match in IPC_RE.finditer(line):
            ipc.append({"api": match.group(1), "channel": match.group(2), "line": line_no})

        for match in CALL_RE.finditer(line):
            name = match.group(1)
            if name not in IGNORED_CALLS and len(calls) < 100:
                calls.add(name)

        for category, pattern in MARKERS.items():
            if category not in markers and pattern.search(line):
                markers.append(category)

    return {
        "path": rel, "sha256": digest, "status": "MAPPED",
        "line_count": len(content.splitlines()),
        "imports": imports, "symbols": symbols, "call_name_candidates": sorted(calls),
        "ipc_references": ipc, "sensitive_api_markers": markers,
    }


def resolve_relative_import(source_path: str, specifier: str, known_paths: set[str]) -> str | None:
    if not specifier.startswith("."):
        return None
    base = PurePosixPath(source_path).parent.joinpath(specifier)
    raw = str(base)
    candidates = [raw]
    suffix = PurePosixPath(raw).suffix.lower()
    if suffix in {".js", ".jsx", ".mjs", ".cjs"}:
        stem = raw[: -len(suffix)]
        candidates.extend(stem + ext for ext in (".ts", ".tsx", ".js", ".jsx", ".mjs", ".cjs"))
    elif not suffix:
        candidates.extend(raw + ext for ext in (".ts", ".tsx", ".js", ".jsx", ".mjs", ".cjs", ".json", ".rs", ".py"))
        candidates.extend(raw + "/index" + ext for ext in (".ts", ".tsx", ".js", ".jsx"))
    for candidate in candidates:
        normalized = str(PurePosixPath(candidate))
        if normalized in known_paths:
            return normalized
    return None


def main() -> None:
    if not SOURCE.is_dir() or not MANIFEST.is_file():
        raise SystemExit("Source checkout or file manifest is missing.")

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
    eligible.sort(key=lambda item: item["path"].lower())

    state = load_json(STATE, {})
    if state.get("source_commit") != SOURCE_COMMIT or state.get("scanner_version") != SCANNER_VERSION:
        state = {
            "schema_version": 1, "source_commit": SOURCE_COMMIT,
            "scanner_version": SCANNER_VERSION, "records": {},
        }
    records = dict(state.get("records", {}))

    queue = [
        row for row in eligible
        if not (
            records.get(row["path"], {}).get("expected_sha256", records.get(row["path"], {}).get("sha256")) == row.get("sha256")
            and records.get(row["path"], {}).get("scanner_version") == SCANNER_VERSION
            and records.get(row["path"], {}).get("status") in {
                "MAPPED", "MAPPING_BLOCKED_OVERSIZE", "MAPPING_BLOCKED_NON_UTF8",
                "MAPPING_REQUIRES_PATH_REVIEW", "MAPPING_HASH_MISMATCH"
            }
        )
    ]
    batch = queue[:BATCH_SIZE]
    processed = 0

    for row in batch:
        rel = row["path"]
        raw_path = SOURCE / rel
        resolved = raw_path.resolve()
        if raw_path.is_symlink() or not resolved.is_relative_to(SOURCE) or not resolved.is_file():
            records[rel] = {"path": rel, "status": "MAPPING_REQUIRES_PATH_REVIEW", "expected_sha256": row.get("sha256", ""), "scanner_version": SCANNER_VERSION, "source_commit": SOURCE_COMMIT}
            processed += 1
            continue
        raw = resolved.read_bytes()
        digest = sha256_bytes(raw)
        if digest != row.get("sha256"):
            records[rel] = {"path": rel, "status": "MAPPING_HASH_MISMATCH", "expected_sha256": row.get("sha256", ""), "current_sha256": digest, "scanner_version": SCANNER_VERSION, "source_commit": SOURCE_COMMIT}
        else:
            record = parse_file(rel, raw, digest)
            record["scanner_version"] = SCANNER_VERSION
            record["source_commit"] = SOURCE_COMMIT
            record["mapped_at"] = now()
            records[rel] = record
        processed += 1

    mapped_records = {
        rel: rec for rel, rec in records.items()
        if rec.get("status") == "MAPPED" and rec.get("source_commit") == SOURCE_COMMIT
    }
    known_paths = set(mapped_records)
    symbol_index: dict[str, set[str]] = {}
    import_edges = []
    unresolved_relative_imports = []
    ipc_index: dict[str, list[dict]] = {}
    call_edges = []

    for rel, rec in sorted(mapped_records.items()):
        for symbol in rec.get("symbols", []):
            symbol_index.setdefault(symbol["name"], set()).add(rel)
        for item in rec.get("imports", []):
            target = resolve_relative_import(rel, item["specifier"], known_paths)
            if target:
                import_edges.append({"from": rel, "to": target, "specifier": item["specifier"], "line": item["line"]})
            elif item["specifier"].startswith("."):
                unresolved_relative_imports.append({"from": rel, **item})
        for item in rec.get("ipc_references", []):
            ipc_index.setdefault(item["channel"], []).append({"path": rel, **item})

    for rel, rec in sorted(mapped_records.items()):
        for name in rec.get("call_name_candidates", []):
            for target in sorted(symbol_index.get(name, set())):
                if target != rel and len(call_edges) < 10000:
                    call_edges.append({"from": rel, "to": target, "symbol_candidate": name})

    duplicate_handlers = {
        channel: refs for channel, refs in ipc_index.items()
        if sum(1 for item in refs if item["api"].startswith("ipcMain.")) > 1
    }
    processed_records = {
        rel: rec for rel, rec in records.items()
        if rec.get("source_commit") == SOURCE_COMMIT
        and rec.get("scanner_version") == SCANNER_VERSION
        and rec.get("status") in {
            "MAPPED", "MAPPING_BLOCKED_OVERSIZE", "MAPPING_BLOCKED_NON_UTF8",
            "MAPPING_REQUIRES_PATH_REVIEW", "MAPPING_HASH_MISMATCH"
        }
    }
    pending = len(eligible) - len(processed_records)
    unresolved = len(processed_records) - len(mapped_records)
    complete = pending == 0
    result = {
        "schema_version": 1, "source_commit": SOURCE_COMMIT,
        "scanner_version": SCANNER_VERSION, "generated_at_utc": now(),
        "eligible_text_files": len(eligible), "mapped_files": len(mapped_records),
        "pending_files": pending, "unresolved_files": unresolved, "stage_complete": complete,
        "import_edges": import_edges, "unresolved_relative_imports": unresolved_relative_imports,
        "symbol_index": {name: sorted(paths) for name, paths in sorted(symbol_index.items())},
        "candidate_call_edges": call_edges, "ipc_channels": ipc_index,
        "possible_duplicate_ipc_handlers": duplicate_handlers,
        "limitations": [
            "This is lexical evidence extraction, not semantic code review.",
            "Call edges are name-based candidates and may be false positives or miss dynamic calls.",
            "Only relative imports resolvable inside the mapped text-file set become import edges.",
            "No source code is transmitted to an external AI service.",
        ],
    }

    state.update({
        "schema_version": 1, "source_commit": SOURCE_COMMIT,
        "scanner_version": SCANNER_VERSION, "records": records,
        "eligible_text_files": len(eligible), "mapped_files": len(mapped_records),
        "pending_files": pending, "last_batch_processed": processed,
        "last_run_at": now(), "stage_complete": complete,
    })
    STATE.parent.mkdir(parents=True, exist_ok=True)
    JSON_REPORT.parent.mkdir(parents=True, exist_ok=True)
    STATE.write_text(json.dumps(state, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    JSON_REPORT.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")

    markdown = [
        "# Natively architecture evidence map", "",
        f"- Source commit: {SOURCE_COMMIT}",
        f"- Eligible text files: {len(eligible)}",
        f"- Mapped files: {len(mapped_records)}",
        f"- Pending files: {pending}",
        f"- Processed but unresolved files: {unresolved}",
        f"- Stage complete: {complete}",
        f"- Local import edges: {len(import_edges)}",
        f"- Unresolved relative imports: {len(unresolved_relative_imports)}",
        f"- Candidate cross-file call edges: {len(call_edges)}",
        f"- IPC channels observed: {len(ipc_index)}",
        f"- Possible duplicate IPC handler channels: {len(duplicate_handlers)}",
        "", "## Important limitations", "",
        "- This is lexical evidence extraction, not semantic code review.",
        "- Candidate call edges require manual/contextual verification.",
        "- A completed map does not mean the source files are audited.",
        "- No source code is sent to an external AI service.", "",
    ]
    MD_REPORT.write_text("\n".join(markdown), encoding="utf-8")

    if TRACKER.exists():
        marker = "\n## Architecture evidence mapping\n"
        base = TRACKER.read_text(encoding="utf-8").split(marker, 1)[0]
        section = [
            "", "## Architecture evidence mapping", "",
            f"- Eligible text files: {len(eligible)}",
            f"- Mapped files: {len(mapped_records)}",
            f"- Pending files: {pending}",
            f"- Processed but unresolved files: {unresolved}",
            f"- Local import edges: {len(import_edges)}",
            f"- Candidate cross-file call edges: {len(call_edges)}",
            f"- IPC channels observed: {len(ipc_index)}",
            f"- Possible duplicate IPC handler channels: {len(duplicate_handlers)}",
            f"- Last batch processed: {processed}",
            f"- Last run (UTC): {state['last_run_at']}",
            "- This is lexical evidence extraction, not semantic audit or file-level sign-off.", "",
        ]
        TRACKER.write_text(base + "\n".join(section), encoding="utf-8")

    print(
        f"architecture_mapped={len(mapped_records)}/{len(eligible)} "
        f"pending={pending} imports={len(import_edges)} candidate_calls={len(call_edges)} "
        f"ipc_channels={len(ipc_index)} stage_complete={complete}"
    )


if __name__ == "__main__":
    main()
