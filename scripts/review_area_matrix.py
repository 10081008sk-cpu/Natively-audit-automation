#!/usr/bin/env python3
"""Reconcile file-level evidence into a transparent 12-area security/architecture coverage matrix."""
from __future__ import annotations

import csv
import json
import re
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "AUDIT/FILE_AUDIT_MANIFEST.csv"
ATTESTATIONS = ROOT / "AUDIT/REVIEW_AREA_ATTESTATIONS.json"
AST_STATE = ROOT / "state/ast_architecture_state.json"
ARCH_STATE = ROOT / "state/architecture_evidence_state.json"
FORMAT_STATE = ROOT / "state/deep_format_review_state.json"
AREA_ASSESSMENTS = ROOT / "AUDIT/REVIEW_AREA_ASSESSMENTS"
REPORT = ROOT / "AUDIT/REVIEW_AREA_COVERAGE.json"
MARKDOWN = ROOT / "AUDIT/REVIEW_AREA_COVERAGE.md"
TRACKER = ROOT / "AUDIT/MASTER_AUDIT_TRACKER.md"

AREAS = {
    "electron_main_preload_browserwindow": {
        "description": "Electron main/preload, BrowserWindow, webContents, navigation and isolation boundaries",
        "paths": [r"^electron/(?:main|preload)(?:\.|/)", r"^electron/.*(?:window|overlay|launcher|browserwindow|webcontents).*"],
        "markers": ["electron", "BrowserWindow", "webContents", "contextBridge"],
    },
    "ipc_authorization_validation": {
        "description": "IPC channel registration, sender authorization, payload validation and bridge exposure",
        "paths": [r"^electron/.*(?:ipc|preload|main|safeipc).*", r"(?:^|/)(?:ipc|safeipc|ipchandlers?)(?:\.|/|$)"],
        "markers": [],
    },
    "filesystem_path_symlink_deletion": {
        "description": "Filesystem boundaries, path traversal, symlinks, deletion, screenshot and archive handling",
        "paths": [r"(?:^|/)(?:file|filesystem|storage|screenshot|download|archive|path)[^/]*(?:/|$)", r"(?:^|/)(?:fileutils|pathutils|filemanager)[^/]*"],
        "markers": ["filesystem", "path_handling"],
    },
    "process_execution_command_injection": {
        "description": "Child-process execution, shell commands, argument construction and command injection",
        "paths": [r"(?:^|/)(?:process|child_process|shell|command|execution|curl|ffmpeg|nativemoduleloader)[^/]*(?:/|$)"],
        "markers": ["process_execution"],
    },
    "network_provider_ssrf_tls_secrets": {
        "description": "Provider networking, URL validation, SSRF, TLS, redirects, credentials and secret handling",
        "paths": [r"(?:^|/)(?:provider|providers|network|http|https|fetch|api|llm|gemini|groq|openai|claude|browser)[^/]*(?:/|$)"],
        "markers": ["network"],
    },
    "authentication_licensing_entitlements": {
        "description": "Authentication, licensing, premium entitlements, subscriptions and authorization bypass",
        "paths": [r"(?:^|/)(?:auth|license|licensing|entitlement|premium|billing|subscription|payment|trial)[^/]*(?:/|$)"],
        "markers": [],
    },
    "audio_stt_models_native_binaries": {
        "description": "Audio capture, STT providers, local models, native modules, Rust and binary loading",
        "paths": [r"(?:^|/)(?:audio|stt|speech|whisper|sherpa|microphone|transcription|recording|nativemodule)[^/]*(?:/|$)", r"\.rs$", r"\.node$"],
        "markers": [],
    },
    "dependencies_supply_chain": {
        "description": "Dependency manifests/lockfiles, install scripts, native dependencies and supply-chain exposure",
        "paths": [r"(^|/)(?:package\.json|package-lock\.json|pnpm-lock\.yaml|yarn\.lock|cargo\.toml|cargo\.lock)$", r"(^|/)\.github/workflows/", r"(?:^|/)(?:scripts|dependencies)(?:/|$)", r"electron-builder"],
        "markers": [],
    },
    "cross_file_architecture_call_graph": {
        "description": "Cross-file imports, call relationships, ownership boundaries and architecture coupling",
        "paths": [r"\.(?:ts|tsx|js|jsx|mjs|cjs|rs|py)$"],
        "markers": [],
    },
    "build_test_packaging_release": {
        "description": "Build configuration, packaging, signing, release workflows and distributable integrity",
        "paths": [r"(?:^|/)(?:scripts|\.github/workflows|tests?|packaging)(?:/|$)", r"(?:vite|electron-builder|webpack|rollup|tsconfig|package\.json|playwright|cypress|jest|vitest)"],
        "markers": [],
    },
    "privacy_data_retention_logging": {
        "description": "Privacy, telemetry, logs, redaction, transcripts, local storage and data retention",
        "paths": [r"(?:^|/)(?:privacy|logging|logger|log|telemetry|analytics|retention|cache|history|transcript|recording|storage)[^/]*(?:/|$)"],
        "markers": [],
    },
    "regression_validation": {
        "description": "Unit/integration/e2e tests, regression fixtures, CI checks and validation evidence",
        "paths": [r"(?:^|/)(?:tests?|fixtures?|e2e|integration|unit|regression|\.github/workflows|scripts)(?:/|$)", r"\.(?:test|spec)\."],
        "markers": [],
    },
}
ACCEPTED = {"AI_REVIEWED", "HUMAN_REVIEWED", "FORMAT_REVIEWED", "EXCLUDED_WITH_REASON"}


def load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8")) if path.is_file() else {}


def main() -> None:
    with MANIFEST.open(newline="", encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle))
    ast = load_json(AST_STATE)
    arch_state = load_json(ARCH_STATE)
    fmt = load_json(FORMAT_STATE)
    ast_records = ast.get("records", {})
    arch_records = arch_state.get("records", {})
    format_records = fmt.get("records", {})
    attestations = load_json(ATTESTATIONS).get("attestations", {})
    results = {}
    for area, spec in AREAS.items():
        patterns = [re.compile(p, re.I) for p in spec["paths"]]
        candidates = []
        excluded_parts = {"node_modules", "target", "dist", "build", "coverage", ".git", ".cache", "vendor", "out", "artifacts", "__pycache__"}
        for row in rows:
            rel = row.get("path", "")
            if any(part.lower() in excluded_parts for part in rel.split("/")):
                continue
            path_match = any(p.search(rel) for p in patterns)
            ast_record = ast_records.get(rel, {})
            arch_record = arch_records.get(rel, {})
            arch_markers = set(arch_record.get("sensitive_api_markers", []))
            ast_api_text = " ".join(str(x.get("api", "")) for x in ast_record.get("sensitive_api_references", []))
            marker_match = any(
                marker in arch_markers or marker.lower() in ast_api_text.lower()
                for marker in spec["markers"]
            ) if spec["markers"] else False
            ipc_match = bool(ast_record.get("ipc_references"))
            if area == "electron_main_preload_browserwindow":
                path_match = path_match or rel in {"electron/main.ts", "electron/preload.ts"}
            if area == "ipc_authorization_validation" and ipc_match:
                path_match = True
            if path_match or marker_match:
                disposition = row.get("audit_disposition", "")
                evidence = row.get("audit_evidence", "")
                fmt_record = format_records.get(rel, {})
                candidates.append({
                    "path": rel,
                    "sha256": row.get("sha256", ""),
                    "disposition": disposition or "PENDING",
                    "evidence": evidence,
                    "file_status": row.get("status", ""),
                    "format_status": fmt_record.get("status", ""),
                    "reason": row.get("audit_reason", ""),
                })
        counts = Counter(item["disposition"] for item in candidates)
        covered = sum(1 for item in candidates if item["disposition"] in ACCEPTED and item["evidence"])
        ai_covered = sum(1 for item in candidates if item["disposition"] == "AI_REVIEWED" and item["evidence"])
        pending = len(candidates) - covered
        ai_pending = len(candidates) - ai_covered
        att = attestations.get(area, {})
        signed = att.get("status") == "VERIFIED" and bool(att.get("reviewer")) and bool(att.get("date")) and bool(att.get("evidence"))
        assessment_path = AREA_ASSESSMENTS / (area + ".json")
        assessment = load_json(assessment_path)
        ai_assessment_complete = assessment.get("source_commit") == (rows[0].get("source_commit", "") if rows else "") and assessment.get("assessment_status") == "COMPLETE"
        results[area] = {
            "description": spec["description"],
            "candidate_file_count": len(candidates),
            "evidence_backed_file_count": covered,
            "pending_file_count": pending,
            "coverage_percent": round(100 * covered / len(candidates), 2) if candidates else 100.0,
            "disposition_counts": dict(counts),
            "ready_for_area_assessment": bool(candidates) and pending == 0,
            "ready_for_ai_area_assessment": bool(candidates) and pending == 0,
            "ai_evidence_backed_file_count": ai_covered,
            "ai_pending_file_count": ai_pending,
            "ai_area_assessment_complete": ai_assessment_complete,
            "ai_area_assessment_evidence": "AUDIT/REVIEW_AREA_ASSESSMENTS/" + area + ".json" if ai_assessment_complete else "",
            "signed_off": signed,
            "candidate_files": candidates,
        }
    report = {
        "schema_version": 1,
        "source_commit": rows[0].get("source_commit", "") if rows else "",
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "required_area_count": len(AREAS),
        "areas_with_complete_file_evidence": sum(1 for item in results.values() if item["ready_for_area_assessment"]),
        "areas_signed_off": sum(1 for item in results.values() if item["signed_off"]),
        "areas_with_ai_assessments": sum(1 for item in results.values() if item["ai_area_assessment_complete"]),
        "areas": results,
        "limitations": [
            "Area membership is a conservative path/AST-marker heuristic and requires review.",
            "File-level AI review is not a human sign-off or runtime validation.",
            "The matrix never creates or upgrades review-area attestations.",
        ],
    }
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    lines = [
        "# Review-area evidence coverage",
        "",
        "- Source commit: " + report["source_commit"],
        "- Areas with complete candidate-file evidence: " + str(report["areas_with_complete_file_evidence"]) + "/" + str(len(AREAS)),
        "- Areas signed off: " + str(report["areas_signed_off"]) + "/" + str(len(AREAS)),
        "",
        "| Review area | Candidate files | Evidence-backed | AI reviewed | Pending | AI assessment | Sign-off |",
        "|---|---:|---:|---:|---:|---|---|",
    ]
    for area, item in results.items():
        lines.append("| " + area + " | " + str(item["candidate_file_count"]) + " | " + str(item["evidence_backed_file_count"]) + " | " + str(item["ai_evidence_backed_file_count"]) + " | " + str(item["pending_file_count"]) + " | " + ("COMPLETE" if item["ai_area_assessment_complete"] else ("READY" if item["ready_for_ai_area_assessment"] else "WAITING")) + " | " + ("VERIFIED" if item["signed_off"] else "NOT SIGNED") + " |")
    lines += ["", "Candidate membership is heuristic. AI file reviews do not constitute human sign-off or runtime validation.", ""]
    MARKDOWN.write_text("\n".join(lines), encoding="utf-8")
    if TRACKER.exists():
        base = TRACKER.read_text(encoding="utf-8").split("\n## Review-area evidence coverage\n", 1)[0]
        section = [
            "", "## Review-area evidence coverage", "",
            f"- Areas with complete candidate-file evidence: {report['areas_with_complete_file_evidence']}/{len(AREAS)}",
            f"- Areas with complete AI assessments: {report['areas_with_ai_assessments']}/{len(AREAS)}",
            f"- Areas signed off: {report['areas_signed_off']}/{len(AREAS)}",
            "- Detailed matrix: AUDIT/REVIEW_AREA_COVERAGE.md",
            "- Candidate membership is heuristic; this does not create sign-offs.", "",
        ]
        TRACKER.write_text(base + "\n".join(section) + "\n", encoding="utf-8")
    print(f"review_area_evidence_ready={report['areas_with_complete_file_evidence']}/{len(AREAS)} signed_off={report['areas_signed_off']}/{len(AREAS)}")


if __name__ == "__main__":
    main()
