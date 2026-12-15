#!/usr/bin/env python3
"""Read-only, bounded format inspection for files the text scanner could not decode."""
from __future__ import annotations
import csv, hashlib, json, os, struct, tarfile, zipfile
from datetime import datetime, timezone
from pathlib import Path

SOURCE = Path(os.environ.get("SOURCE_DIR", "source/natively-source/Natively Source Code")).resolve()
INPUT = Path("AUDIT/FILE_AUDIT_MANIFEST.csv")
STATE = Path("state/format_aware_state.json")
OUTPUT = Path("AUDIT/FORMAT_AWARE_MANIFEST.csv")
REPORT = Path("reports/format_aware_findings.json")
BATCH = max(1, min(int(os.environ.get("FORMAT_BATCH_SIZE", "25")), 100))
SCANNER_VERSION = 1
CHUNK = 1024 * 1024

def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        while True:
            block = f.read(CHUNK)
            if not block:
                break
            h.update(block)
    return h.hexdigest()

def detect(path: Path, head: bytes, size: int) -> tuple[str, list[str]]:
    ext = path.suffix.lower()
    notes = []
    if head.startswith(b"\x89PNG\r\n\x1a\n"):
        fmt = "PNG image"
        if len(head) >= 24:
            w, h = struct.unpack(">II", head[16:24])
            notes.append(f"dimensions={w}x{h}")
    elif head.startswith((b"GIF87a", b"GIF89a")):
        fmt = "GIF image"
        if len(head) >= 10:
            w, h = struct.unpack("<HH", head[6:10])
            notes.append(f"dimensions={w}x{h}")
    elif head.startswith(b"\xff\xd8\xff"):
        fmt = "JPEG image"
    elif head.startswith(b"RIFF") and head[8:12] == b"WEBP":
        fmt = "WebP image"
    elif head.startswith(b"icns"):
        fmt = "Apple ICNS image"
    elif head.startswith(b"\x00\x00\x01\x00"):
        fmt = "Windows ICO image"
    elif head.startswith(b"wOF2"):
        fmt = "WOFF2 font"
    elif head.startswith(b"wOFF"):
        fmt = "WOFF font"
    elif head.startswith(b"OTTO"):
        fmt = "OpenType font"
    elif head.startswith(b"\x00\x01\x00\x00") or head.startswith(b"true"):
        fmt = "TrueType font"
    elif head.startswith(b"ttcf"):
        fmt = "TrueType collection"
    elif head.startswith(b"MZ"):
        fmt = "Windows PE executable or DLL"
        notes.append("Requires import-table/signature inspection; never executed.")
    elif head.startswith(b"\x7fELF"):
        fmt = "ELF executable or shared library"
        notes.append("Requires architecture/dependency inspection; never executed.")
    elif head.startswith(b"!<arch>\n"):
        fmt = "Unix ar archive (likely Rust .rlib or static library)"
        notes.append("Archive members require bounded listing; never extracted or executed.")
    elif head.startswith(b"Microsoft C/C++ MSF 7.00"):
        fmt = "Microsoft PDB debug database"
    elif head.startswith(b"PK\x03\x04") or head.startswith(b"PK\x05\x06") or head.startswith(b"PK\x07\x08"):
        fmt = "ZIP-compatible archive"
        try:
            with zipfile.ZipFile(path) as z:
                infos = z.infolist()[:5001]
                if len(infos) > 5000:
                    notes.append("archive_entry_limit_exceeded")
                unsafe = [i.filename for i in infos if i.filename.startswith(("/", "\\")) or ".." in Path(i.filename).parts]
                if unsafe:
                    notes.append(f"unsafe_archive_paths={len(unsafe)}")
                encrypted = sum(1 for i in infos if i.flag_bits & 1)
                if encrypted:
                    notes.append(f"encrypted_entries={encrypted}")
                total = sum(i.file_size for i in infos)
                if total > 1024 * 1024 * 1024:
                    notes.append("archive_expanded_size_over_1GiB")
                notes.append(f"archive_entries={len(infos)}")
                notes.append(f"archive_uncompressed_bytes={total}")
        except Exception as e:
            notes.append(f"archive_metadata_error={type(e).__name__}")
    elif head.startswith(b"%PDF-"):
        fmt = "PDF document"
    elif head.startswith(b"\x1f\x8b"):
        fmt = "GZIP compressed data"
    elif head.startswith(b"7z\xbc\xaf\x27\x1c"):
        fmt = "7-Zip archive"
    elif head.startswith(b"\x28\xb5\x2f\xfd"):
        fmt = "Zstandard compressed data"
    elif len(head) >= 12 and head[4:8] == b"ftyp":
        fmt = "ISO base media (MP4/MOV)"
    elif head.startswith(b"\x1a\x45\xdf\xa3"):
        fmt = "Matroska/WebM media"
    elif ext == ".onnx":
        fmt = "ONNX model (extension identified; graph not parsed)"
        notes.append("Requires ONNX protobuf/graph inspection; weights not executed.")
    elif ext in (".rmeta",):
        fmt = "Rust compiler metadata (extension identified)"
    elif ext in (".node", ".dll", ".so", ".dylib", ".exe"):
        fmt = "Native executable/library (extension identified; signature unconfirmed)"
    elif ext in (".rlib", ".lib", ".exp"):
        fmt = "Native static-library/linker artifact (extension identified)"
    elif ext in (".pdb",):
        fmt = "Microsoft PDB (extension identified)"
    else:
        fmt = f"Unrecognized binary or data (extension={ext or 'none'})"
        notes.append("Manual format identification required.")
    if size > 2 * 1024 * 1024:
        notes.append("oversized_for_original_text_scanner")
    return fmt, notes

def main():
    if not SOURCE.is_dir():
        raise SystemExit(f"Source directory missing: {SOURCE}")
    with INPUT.open(newline="", encoding="utf-8") as f:
        blocked = [r for r in csv.DictReader(f) if r.get("status", "").startswith("BLOCKED")]
    source_commit = os.environ.get("SOURCE_COMMIT", "unknown")
    state = json.loads(STATE.read_text(encoding="utf-8")) if STATE.exists() else {}
    if state.get("source_commit") != source_commit or state.get("scanner_version") != SCANNER_VERSION:
        state = {"source_commit": source_commit, "scanner_version": SCANNER_VERSION, "next_index": 0, "records": {}}
    start = min(int(state.get("next_index", 0)), len(blocked))
    batch = blocked[start:start + BATCH]
    records = dict(state.get("records", {}))
    findings = []
    for row in batch:
        rel = row["path"]
        raw_path = SOURCE / rel
        p = raw_path.resolve()
        result = {"path": rel, "source_commit": source_commit, "expected_sha256": row.get("sha256", ""), "expected_bytes": int(row.get("bytes") or 0), "inspected_at": datetime.now(timezone.utc).isoformat(), "scanner_version": SCANNER_VERSION}
        if raw_path.is_symlink():
            result.update(status="SYMLINK_REQUIRES_REVIEW", format="symbolic link", notes=["Link target not followed for format inspection."])
        elif not p.is_relative_to(SOURCE):
            result.update(status="PATH_ESCAPES_SOURCE", format="untrusted path", notes=["Resolved path escapes source root."])
        elif not p.is_file():
            result.update(status="MISSING_OR_NOT_REGULAR_FILE", format="unknown", notes=["Path is missing or not a regular file."])
        else:
            size = p.stat().st_size
            digest = sha256_file(p)
            with p.open("rb") as f:
                head = f.read(65536)
            fmt, notes = detect(p, head, size)
            result.update(current_sha256=digest, current_bytes=size, format=fmt, notes=notes)
            if digest != row.get("sha256"):
                result["status"] = "HASH_MISMATCH_REQUIRES_REVALIDATION"
                result["notes"].append("Current bytes differ from the inventory manifest.")
            elif fmt.startswith("Unrecognized"):
                result["status"] = "FORMAT_UNRESOLVED"
            elif "Windows PE" in fmt or "ELF" in fmt or "ONNX" in fmt or "Rust" in fmt or "static-library" in fmt or "PDB" in fmt:
                result["status"] = "FORMAT_IDENTIFIED_DEEP_REVIEW_REQUIRED"
            else:
                result["status"] = "FORMAT_IDENTIFIED_METADATA_ONLY"
        records[rel] = result
        if result["status"] != "FORMAT_IDENTIFIED_METADATA_ONLY":
            findings.append(result)
    next_index = start + len(batch)
    complete = next_index >= len(blocked)
    state.update(next_index=next_index, total_blocked=len(blocked), inspected_count=len(records), last_batch_start=start, last_batch_end=next_index, last_run_at=datetime.now(timezone.utc).isoformat(), complete=complete, records=records)
    STATE.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    STATE.write_text(json.dumps(state, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    with OUTPUT.open("w", newline="", encoding="utf-8") as f:
        fields=["path","source_commit","expected_sha256","current_sha256","expected_bytes","current_bytes","format","status","inspected_at","notes","scanner_version"]
        writer=csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        for rel, rec in sorted(records.items()):
            writer.writerow({**rec, "notes":"; ".join(rec.get("notes", []))})
    REPORT.write_text(json.dumps({"source_commit":source_commit,"batch_start":start,"batch_end":next_index,"total_blocked":len(blocked),"complete":complete,"findings":findings},indent=2)+"\n",encoding="utf-8")
    tracker = Path("AUDIT/MASTER_AUDIT_TRACKER.md")
    if tracker.exists():
        base = tracker.read_text(encoding="utf-8").split("\n## Format-aware inspection\n", 1)[0]
        status_counts = {}
        for rec in records.values():
            key = rec.get("status", "UNKNOWN")
            status_counts[key] = status_counts.get(key, 0) + 1
        section = ["", "## Format-aware inspection", "", f"- Blocked files in scope: {len(blocked)}", f"- Inspected in this cycle: {len(records)} / {len(blocked)}", f"- Current batch cursor: {next_index} / {len(blocked)}", f"- Inspection complete: {complete}", "- This stage identifies formats and extracts limited metadata; it does not mark files AUDITED.", "", "### Format inspection statuses", ""]
        section.extend([f"- {k}: {v}" for k, v in sorted(status_counts.items())])
        tracker.write_text(base + "\n" + "\n".join(section) + "\n", encoding="utf-8")
    print(f"format_aware_processed={len(batch)} range={start}:{next_index} total_blocked={len(blocked)} complete={complete}")

if __name__ == "__main__":
    main()
