#!/usr/bin/env python3
"""Bounded, non-executing metadata inspection for binary, oversized, and unresolved files."""
from __future__ import annotations

import csv
import hashlib
import json
import math
import os
import re
import shutil
import struct
import subprocess
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

SOURCE = Path(os.environ.get("SOURCE_DIR", "source/natively-source/Natively Source Code")).resolve()
FORMAT_STATE = Path("state/format_aware_state.json")
STATE = Path("state/deep_format_review_state.json")
REPORT = Path("reports/deep_format_review.json")
CSV_REPORT = Path("AUDIT/DEEP_FORMAT_REVIEW.csv")
TRACKER = Path("AUDIT/MASTER_AUDIT_TRACKER.md")
SOURCE_COMMIT = os.environ.get("SOURCE_COMMIT", "unknown")
BATCH = max(1, min(int(os.environ.get("DEEP_FORMAT_BATCH_SIZE", "100")), 150))
TOOL_TIMEOUT = 12
MAX_CAPTURE = 12000


def now() -> str:
    return datetime.now(timezone.utc).isoformat()


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def entropy(sample: bytes) -> float:
    if not sample:
        return 0.0
    counts = Counter(sample)
    n = len(sample)
    return round(-sum((v / n) * math.log2(v / n) for v in counts.values()), 3)


def read_varint(data: bytes, pos: int) -> tuple[int, int]:
    value = 0
    shift = 0
    while pos < len(data) and shift < 70:
        byte = data[pos]
        pos += 1
        value |= (byte & 0x7F) << shift
        if not (byte & 0x80):
            return value, pos
        shift += 7
    raise ValueError("invalid protobuf varint")


def protobuf_fields(data: bytes):
    pos = 0
    while pos < len(data):
        tag, pos = read_varint(data, pos)
        number, wire = tag >> 3, tag & 7
        if number <= 0:
            raise ValueError("invalid protobuf field number")
        if wire == 0:
            value, pos = read_varint(data, pos)
        elif wire == 1:
            value = data[pos:pos + 8]
            pos += 8
        elif wire == 2:
            length, pos = read_varint(data, pos)
            if length > len(data) - pos:
                raise ValueError("protobuf field length exceeds remaining bytes")
            value = data[pos:pos + length]
            pos += length
        elif wire == 5:
            value = data[pos:pos + 4]
            pos += 4
        else:
            raise ValueError("unsupported protobuf wire type")
        yield number, wire, value


def decode_text(value: bytes) -> str:
    return value.decode("utf-8", errors="replace")[:256]


def parse_onnx_value_info(data: bytes) -> dict:
    result = {"name": ""}
    for number, wire, value in protobuf_fields(data):
        if number == 1 and wire == 2:
            result["name"] = decode_text(value)
        elif number == 2 and wire == 2:
            for type_number, type_wire, type_value in protobuf_fields(value):
                if type_number == 1 and type_wire == 2:
                    for tensor_number, tensor_wire, tensor_value in protobuf_fields(type_value):
                        if tensor_number == 1 and tensor_wire == 0:
                            result["element_type"] = tensor_value
                        elif tensor_number == 2 and tensor_wire == 2:
                            dims = []
                            for dim_number, dim_wire, dim_value in protobuf_fields(tensor_value):
                                if dim_number == 1 and dim_wire == 2:
                                    dim = {}
                                    for dn, dw, dv in protobuf_fields(dim_value):
                                        if dn == 1 and dw == 0:
                                            dim["value"] = dv
                                        elif dn == 2 and dw == 2:
                                            dim["parameter"] = decode_text(dv)
                                    dims.append(dim)
                            result["shape"] = dims
    return result


def inspect_onnx(path: Path) -> dict:
    """Read ONNX protobuf metadata only; tensor weight payloads are skipped, never executed."""
    data = path.read_bytes()
    result = {"file_bytes": len(data), "parser": "bounded ONNX protobuf metadata reader"}
    graph = None
    opsets = []
    for number, wire, value in protobuf_fields(data):
        if number == 1 and wire == 0:
            result["ir_version"] = value
        elif number == 2 and wire == 2:
            result["producer_name"] = decode_text(value)
        elif number == 3 and wire == 2:
            result["producer_version"] = decode_text(value)
        elif number == 7 and wire == 2:
            graph = value
        elif number == 8 and wire == 2:
            item = {}
            for on, ow, ov in protobuf_fields(value):
                if on == 1 and ow == 2:
                    item["domain"] = decode_text(ov)
                elif on == 2 and ow == 0:
                    item["version"] = ov
            opsets.append(item)
    if graph is None:
        raise ValueError("ONNX ModelProto has no graph field")
    nodes = []
    inputs = []
    outputs = []
    initializers = 0
    graph_name = ""
    for number, wire, value in protobuf_fields(graph):
        if number == 1 and wire == 2:
            node = {"op_type": "", "domain": "", "name": ""}
            for nn, nw, nv in protobuf_fields(value):
                if nn == 3 and nw == 2:
                    node["name"] = decode_text(nv)
                elif nn == 4 and nw == 2:
                    node["op_type"] = decode_text(nv)
                elif nn == 7 and nw == 2:
                    node["domain"] = decode_text(nv)
            nodes.append(node)
        elif number == 2 and wire == 2:
            graph_name = decode_text(value)
        elif number == 5 and wire == 2:
            initializers += 1
        elif number == 11 and wire == 2:
            inputs.append(parse_onnx_value_info(value))
        elif number == 12 and wire == 2:
            outputs.append(parse_onnx_value_info(value))
    ops = Counter(node["op_type"] or "UNKNOWN" for node in nodes)
    result.update({
        "graph_name": graph_name,
        "node_count": len(nodes),
        "operator_counts": dict(ops.most_common(40)),
        "custom_operator_domains": sorted({node["domain"] for node in nodes if node["domain"]}),
        "initializer_count": initializers,
        "inputs": inputs[:100],
        "outputs": outputs[:100],
        "opsets": opsets,
        "tensor_weights_executed": False,
    })
    return result


def run_tool(name: str, args: list[str], path: Path) -> dict:
    executable = shutil.which(name)
    if not executable:
        return {"tool": name, "available": False}
    try:
        result = subprocess.run(
            [executable, *args, str(path)],
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            errors="replace",
            timeout=TOOL_TIMEOUT,
            check=False,
        )
        output = result.stdout[:MAX_CAPTURE]
        return {
            "tool": name,
            "available": True,
            "exit_code": result.returncode,
            "timed_out": False,
            "output": output,
            "truncated": len(result.stdout) > MAX_CAPTURE,
        }
    except subprocess.TimeoutExpired:
        return {"tool": name, "available": True, "timed_out": True, "output": ""}
    except Exception as exc:
        return {"tool": name, "available": True, "error": type(exc).__name__}


def inspect_one(rel: str, expected_sha: str, expected_bytes: int) -> dict:
    raw_path = SOURCE / rel
    result = {
        "path": rel,
        "source_commit": SOURCE_COMMIT,
        "expected_sha256": expected_sha,
        "expected_bytes": expected_bytes,
        "inspected_at": now(),
        "status": "PENDING",
        "tools": {},
        "notes": [],
    }
    try:
        if raw_path.is_symlink():
            result.update(status="PATH_REVIEW_REQUIRED", notes=["Symbolic link not followed."])
            return result
        path = raw_path.resolve()
        if not path.is_relative_to(SOURCE) or not path.is_file():
            result.update(status="PATH_REVIEW_REQUIRED", notes=["Missing, non-regular, or escaping path."])
            return result
        size = path.stat().st_size
        digest = sha256_file(path)
        result.update(current_sha256=digest, current_bytes=size)
        if digest != expected_sha:
            result.update(status="HASH_MISMATCH_REQUIRES_REINVENTORY")
            return result
        with path.open("rb") as handle:
            head = handle.read(1024 * 1024)
        result["sample_entropy_bits_per_byte"] = entropy(head)
        result["header_hex"] = head[:32].hex()
        file_info = run_tool("file", ["-b", "--"], path)
        result["tools"]["file"] = file_info
        file_text = file_info.get("output", "").lower()
        suffix = path.suffix.lower()

        if head.startswith(b"\x7fELF") or "elf" in file_text:
            result["tools"]["readelf_header"] = run_tool("readelf", ["-h"], path)
            result["tools"]["readelf_dynamic"] = run_tool("readelf", ["-d"], path)
        elif head.startswith(b"MZ") or "pe32" in file_text or "pe32+" in file_text:
            result["tools"]["objdump_pe_headers"] = run_tool("objdump", ["-p"], path)
        elif head.startswith(b"!<arch>\n") or suffix in {".rlib", ".a", ".lib"}:
            result["tools"]["archive_members"] = run_tool("ar", ["t"], path)
        elif suffix == ".onnx":
            try:
                result["onnx_metadata"] = inspect_onnx(path)
            except Exception as exc:
                result["onnx_metadata"] = {"parse_error": type(exc).__name__, "tensor_weights_executed": False}
                result["notes"].append("ONNX protobuf metadata parsing failed; format-specific follow-up required.")
        elif suffix in {".rmeta", ".pdb", ".node", ".dll", ".so", ".dylib", ".exe"}:
            result["notes"].append("Opaque compiler/native artifact; metadata only, no execution or loading.")
        elif not file_info.get("available"):
            result["notes"].append("The 'file' utility is unavailable; only hash/header/entropy checks ran.")

        # Inspect printable runs only in the bounded 1 MiB sample; never persist raw strings.
        printable_runs = re.findall(rb"[\x20-\x7e]{8,}", head)
        lowered_runs = [item.lower() for item in printable_runs]
        result["strings_scan"] = {
            "sampled_bytes": len(head),
            "printable_run_count_in_sample": len(printable_runs),
            "credential_keyword_indicators_in_sample": sum(
                1 for item in lowered_runs
                if any(word in item for word in (b"api_key", b"access_token", b"client_secret", b"password", b"private key"))
            ),
            "raw_strings_saved": False,
            "full_file_strings_extracted": False,
        }

        tool_names = [v for v in result["tools"].values() if isinstance(v, dict)]
        if file_info.get("available") and file_info.get("exit_code") == 0:
            result["status"] = "DEEP_STATIC_METADATA_CAPTURED"
        else:
            result["status"] = "DEEP_INSPECTION_LIMITED"
        if result.get("onnx_metadata", {}).get("parse_error"):
            result["status"] = "DEEP_INSPECTION_LIMITED"
        if any(t.get("timed_out") for t in tool_names):
            result["notes"].append("One or more metadata tools timed out; follow-up required.")
        result["notes"].append("Static metadata only. No binary was executed, loaded, extracted, or declared safe.")
    except Exception as exc:
        result.update(status="INSPECTION_ERROR", error_type=type(exc).__name__)
    return result


def main() -> None:
    if not SOURCE.is_dir() or not FORMAT_STATE.is_file():
        raise SystemExit("Source directory or format-aware checkpoint is missing.")
    format_state = json.loads(FORMAT_STATE.read_text(encoding="utf-8"))
    if format_state.get("source_commit") != SOURCE_COMMIT:
        raise SystemExit("Format-aware checkpoint source commit mismatch.")
    records = format_state.get("records", {})
    eligible = [
        (rel, rec) for rel, rec in sorted(records.items())
        if rec.get("status") != "FORMAT_IDENTIFIED_METADATA_ONLY"
    ]
    state = json.loads(STATE.read_text(encoding="utf-8")) if STATE.exists() else {}
    if state.get("source_commit") != SOURCE_COMMIT:
        state = {"source_commit": SOURCE_COMMIT, "next_index": 0, "records": {}}
    saved = dict(state.get("records", {}))
    start = min(int(state.get("next_index", 0)), len(eligible))
    batch = eligible[start:start + BATCH]
    for rel, rec in batch:
        saved[rel] = inspect_one(rel, rec.get("expected_sha256", ""), int(rec.get("expected_bytes") or 0))
    next_index = start + len(batch)
    counts = Counter(item.get("status", "UNKNOWN") for item in saved.values())
    complete = next_index >= len(eligible)
    state.update({
        "source_commit": SOURCE_COMMIT,
        "total_eligible": len(eligible),
        "next_index": next_index,
        "inspected_count": len(saved),
        "last_batch_start": start,
        "last_batch_end": next_index,
        "last_run_at": now(),
        "complete": complete,
        "status_counts": dict(counts),
        "records": saved,
    })
    STATE.parent.mkdir(parents=True, exist_ok=True)
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    CSV_REPORT.parent.mkdir(parents=True, exist_ok=True)
    STATE.write_text(json.dumps(state, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    REPORT.write_text(json.dumps({
        "source_commit": SOURCE_COMMIT,
        "generated_at_utc": now(),
        "total_eligible": len(eligible),
        "inspected_count": len(saved),
        "pending_count": len(eligible) - len(saved),
        "complete": complete,
        "status_counts": dict(counts),
        "limitations": [
            "This is non-executing static metadata inspection, not a security verdict.",
            "Opaque model/native/compiler artifacts may require format-specific parsers and expert review.",
            "Extracted strings are never written to reports to avoid leaking possible secrets.",
            "No source files are modified.",
        ],
        "files": saved,
    }, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    fields = ["path", "source_commit", "expected_sha256", "current_sha256", "expected_bytes", "current_bytes", "status", "sample_entropy_bits_per_byte", "header_hex", "inspected_at", "notes", "tools", "strings_scan", "error_type"]
    with CSV_REPORT.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        for rel, item in sorted(saved.items()):
            output = {key: item.get(key, "") for key in fields}
            output["notes"] = "; ".join(item.get("notes", []))
            output["tools"] = json.dumps(item.get("tools", {}), sort_keys=True)
            output["strings_scan"] = json.dumps(item.get("strings_scan", {}), sort_keys=True)
            writer.writerow(output)
    if TRACKER.exists():
        base = TRACKER.read_text(encoding="utf-8").split("\n## Deep format inspection\n", 1)[0]
        section = [
            "", "## Deep format inspection", "",
            f"- Eligible binary/oversized/unresolved files: {len(eligible)}",
            f"- Inspected: {len(saved)} / {len(eligible)}",
            f"- Pending: {len(eligible) - len(saved)}",
            f"- Inspection complete: {complete}",
            f"- Status counts: {dict(counts)}",
            "- Static metadata only; no file is marked AUDITED or declared safe.", "",
        ]
        TRACKER.write_text(base + "\n".join(section) + "\n", encoding="utf-8")
    print(f"deep_format_processed={len(batch)} range={start}:{next_index} total={len(eligible)} complete={complete} statuses={dict(counts)}")


if __name__ == "__main__":
    main()
