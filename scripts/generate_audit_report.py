#!/usr/bin/env python3
"""Generate a transparent evidence-backed audit report and repair roadmap."""
from __future__ import annotations

import csv
import json
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "AUDIT/FILE_AUDIT_MANIFEST.csv"
GATE = ROOT / "AUDIT/FINAL_AUDIT_GATE.json"
AREAS = ROOT / "AUDIT/REVIEW_AREA_COVERAGE.json"
METRICS = ROOT / "reports/semantic_review_metrics.json"
FORMAT_STATE = ROOT / "state/format_aware_state.json"
DEEP_FORMAT_STATE = ROOT / "state/deep_format_review_state.json"
AST_STATE = ROOT / "state/ast_architecture_state.json"
HISTORICAL = ROOT / "AUDIT/HISTORICAL_REVIEW_RECONCILIATION.json"
ARCH = ROOT / "reports/architecture_evidence.json"
DEEP_STATIC = ROOT / "reports/deep_static_findings.json"
REPORT_JSON = ROOT / "AUDIT/FINAL_AUDIT_REPORT.json"
REPORT_MD = ROOT / "AUDIT/FINAL_AUDIT_REPORT.md"
ROADMAP = ROOT / "AUDIT/FINAL_REPAIR_ROADMAP.md"


def load(path: Path, default=None):
    if not path.is_file():
        return default if default is not None else {}
    return json.loads(path.read_text(encoding="utf-8"))


def read_ai_findings(rows: list[dict]) -> tuple[list[dict], int, int]:
    findings = []
    parsed = 0
    skipped = 0
    for row in rows:
        if row.get("audit_disposition") != "AI_REVIEWED":
            continue
        evidence = row.get("audit_evidence", "").split("#", 1)[0]
        if not evidence:
            skipped += 1
            continue
        path = (ROOT / evidence).resolve()
        if not path.is_relative_to(ROOT) or not path.is_file():
            skipped += 1
            continue
        try:
            content = path.read_text(encoding="utf-8")
            marker = "## Structured review\n"
            if marker not in content:
                skipped += 1
                continue
            payload = json.loads(content.split(marker, 1)[1].strip())
            parsed += 1
            for item in payload.get("findings", []):
                if not isinstance(item, dict):
                    continue
                findings.append({
                    "path": row.get("path", ""),
                    "id": item.get("id", "UNSPECIFIED"),
                    "severity": str(item.get("severity", "UNKNOWN")).upper(),
                    "title": item.get("title", "Untitled finding"),
                    "evidence": item.get("evidence", ""),
                    "impact": item.get("impact", ""),
                    "recommendation": item.get("recommendation", ""),
                    "confidence": item.get("confidence", ""),
                    "review_evidence": evidence,
                    "classification": "AI_REPORTED_REQUIRES_VALIDATION",
                })
        except Exception:
            skipped += 1
    unique = {}
    for item in findings:
        key = (item["path"], item["id"], item["evidence"], item["title"])
        unique[key] = item
    return list(unique.values()), parsed, skipped


def main() -> None:
    if not MANIFEST.is_file() or not GATE.is_file():
        raise SystemExit("Manifest or final gate report is missing.")
    with MANIFEST.open(newline="", encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle))
    gate = load(GATE)
    areas = load(AREAS)
    metrics = load(METRICS)
    format_state = load(FORMAT_STATE)
    deep_format = load(DEEP_FORMAT_STATE)
    ast_state = load(AST_STATE)
    historical = load(HISTORICAL)
    architecture = load(ARCH)
    deep_static = load(DEEP_STATIC)
    findings, parsed_reviews, skipped_reviews = read_ai_findings(rows)

    manifest_status = Counter(row.get("status", "UNKNOWN") for row in rows)
    dispositions = Counter(row.get("audit_disposition") or "PENDING" for row in rows)
    severity_counts = Counter(item["severity"] for item in findings)
    format_counts = Counter(item.get("status", "UNKNOWN") for item in format_state.get("records", {}).values())
    deep_format_counts = Counter(item.get("status", "UNKNOWN") for item in deep_format.get("records", {}).values())
    ast_status_counts = Counter(item.get("status", "UNKNOWN") for item in ast_state.get("records", {}).values())
    area_items = areas.get("areas", {})
    generated = datetime.now(timezone.utc).isoformat()
    status = "FINAL_GATE_PASSED" if gate.get("status") == "PASS" else "PROVISIONAL_BLOCKED"

    report = {
        "schema_version": 1,
        "status": status,
        "generated_at_utc": generated,
        "source_repository": "10081008sk-cpu/Natively-source-code-",
        "source_branch": "source-audit-NativelyTrial-1",
        "source_commit": gate.get("source_commit", ""),
        "source_repository_modified": False,
        "final_gate": gate.get("status", "UNKNOWN"),
        "blocker_count": gate.get("blocker_count", len(gate.get("blockers", []))),
        "inventory_paths": len(rows),
        "manifest_status_counts": dict(manifest_status),
        "audit_disposition_counts": dict(dispositions),
        "gemini_successful_reviews": metrics.get("gemini_successful_reviews_total", metrics.get("semantic_state_completed", 0)),
        "evidence_backed_ai_file_reviews": gate.get("ai_reviewed_files", 0),
        "parsed_ai_review_documents": parsed_reviews,
        "unparsed_or_missing_ai_review_documents": skipped_reviews,
        "ai_reported_finding_count": len(findings),
        "ai_reported_finding_severity_counts": dict(severity_counts),
        "unverified_static_heuristic_indicators": deep_static.get("heuristic_indicator_count", 0),
        "format_inspection": {
            "total_blocked": format_state.get("total_blocked", 0),
            "inspected": format_state.get("inspected_count", 0),
            "status_counts": dict(format_counts),
        },
        "deep_format_inspection": {
            "eligible": deep_format.get("total_eligible", 0),
            "inspected": deep_format.get("inspected_count", 0),
            "pending": max(0, deep_format.get("total_eligible", 0) - deep_format.get("inspected_count", 0)),
            "status_counts": dict(deep_format_counts),
        },
        "architecture_evidence": {
            "lexical_mapped_files": architecture.get("mapped_files", 0),
            "lexical_pending_files": architecture.get("pending_files", 0),
            "ast_eligible_js_ts_files": ast_state.get("eligible_files", 0),
            "ast_parsed_files": ast_state.get("parsed_files", 0),
            "ast_pending_files": ast_state.get("pending_files", 0),
            "ast_status_counts": dict(ast_status_counts),
        },
        "historical_review_reconciliation": {
            "reports_available": sum(1 for item in historical.get("reports", []) if item.get("status") == "AVAILABLE_HISTORICAL_ONLY"),
            "reports_expected": len(historical.get("reports", [])),
            "hash_matches_current_source": historical.get("file_hash_evidence_counts", {}).get("HASH_MATCH_CURRENT_SOURCE", 0),
            "hash_mismatches_stale": historical.get("file_hash_evidence_counts", {}).get("HASH_MISMATCH_STALE_EVIDENCE", 0),
            "paths_not_in_current_manifest": historical.get("file_hash_evidence_counts", {}).get("NOT_IN_CURRENT_MANIFEST", 0),
            "natively_import_report_status": historical.get("natively_import_report_status", "NOT_RECONCILED"),
        },
        "review_area_coverage": {
            "areas_with_complete_candidate_file_evidence": areas.get("areas_with_complete_file_evidence", 0),
            "areas_with_ai_assessments": areas.get("areas_with_ai_assessments", 0),
            "areas_signed_off": areas.get("areas_signed_off", gate.get("signed_review_areas", 0)),
            "required_areas": areas.get("required_area_count", gate.get("required_review_areas", 12)),
            "per_area": {
                name: {
                    "candidate_files": item.get("candidate_file_count", 0),
                    "evidence_backed_files": item.get("evidence_backed_file_count", 0),
                    "pending_files": item.get("pending_file_count", 0),
                    "coverage_percent": item.get("coverage_percent", 0),
                    "ready_for_area_assessment": item.get("ready_for_area_assessment", False),
                    "ai_area_assessment_complete": item.get("ai_area_assessment_complete", False),
                    "ai_evidence_backed_file_count": item.get("ai_evidence_backed_file_count", 0),
                    "ai_pending_file_count": item.get("ai_pending_file_count", 0),
                    "signed_off": item.get("signed_off", False),
                }
                for name, item in area_items.items()
            },
        },
        "ai_reported_findings": findings,
        "top_gate_blockers": gate.get("blockers", [])[:100],
        "limitations": [
            "A green GitHub Actions run means the bounded automation batch completed; it does not mean the source audit passed.",
            "AI-reported findings require source-context validation and must not be treated as confirmed vulnerabilities without verification.",
            "Static rule indicators are unverified triage signals, not confirmed defects.",
            "AST and lexical call edges are structural candidates and can miss dynamic/runtime behavior.",
            "Binary metadata inspection does not prove a binary or model is safe.",
            "Automated AI review is not human sign-off or runtime validation.",
            "No zero-defect guarantee is made.",
        ],
    }
    REPORT_JSON.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")

    lines = [
        "# Natively source-code audit report",
        "",
        "**Status: " + ("FINAL GATE PASSED" if status == "FINAL_GATE_PASSED" else "PROVISIONAL — AUDIT BLOCKED") + "**",
        "",
        "- Generated (UTC): " + generated,
        "- Source repository: " + report["source_repository"],
        "- Source branch: " + report["source_branch"],
        "- Approved source commit: " + report["source_commit"],
        "- Source repository modified: No",
        "- Evidence-based final gate: " + str(gate.get("status", "UNKNOWN")),
        "- Remaining gate blockers: " + str(report["blocker_count"]),
        "",
        "## Inventory and review counts",
        "",
        "- Inventory paths: " + str(len(rows)),
        "- Gemini successful semantic reviews: " + str(report["gemini_successful_reviews"]),
        "- Evidence-backed AI file reviews: " + str(report["evidence_backed_ai_file_reviews"]),
        "- Human-reviewed files: " + str(gate.get("human_reviewed_files", 0)),
        "- Format-reviewed files: " + str(gate.get("format_reviewed_files", 0)),
        "- Parsed AI review documents: " + str(parsed_reviews),
        "- AI-reported findings (unverified): " + str(len(findings)),
        "- Static heuristic indicators (unverified): " + str(report["unverified_static_heuristic_indicators"]),
        "",
        "### Manifest inventory status",
        "",
    ]
    lines.extend("- " + k + ": " + str(v) for k, v in sorted(manifest_status.items()))
    lines += ["", "### Audit dispositions", ""]
    lines.extend("- " + k + ": " + str(v) for k, v in sorted(dispositions.items()))
    lines += [
        "",
        "## Binary and oversized-file inspection",
        "",
        "- Format-aware inspected: " + str(format_state.get("inspected_count", 0)) + "/" + str(format_state.get("total_blocked", 0)),
        "- Deep-format inspected: " + str(deep_format.get("inspected_count", 0)) + "/" + str(deep_format.get("total_eligible", 0)),
        "- Deep-format pending: " + str(report["deep_format_inspection"]["pending"]),
        "",
        "## Architecture evidence",
        "",
        "- Lexically mapped text files: " + str(architecture.get("mapped_files", 0)),
        "- AST-parsed JS/TS files: " + str(ast_state.get("parsed_files", 0)) + "/" + str(ast_state.get("eligible_files", 0)),
        "- AST files pending: " + str(ast_state.get("pending_files", 0)),
        "",
        "## Historical module evidence",
        "",
        "- Historical module reports available: " + str(report["historical_review_reconciliation"]["reports_available"]) + "/" + str(report["historical_review_reconciliation"]["reports_expected"]),
        "- Historical per-file hashes matching current source: " + str(report["historical_review_reconciliation"]["hash_matches_current_source"]),
        "- Historical per-file hashes stale/mismatched: " + str(report["historical_review_reconciliation"]["hash_mismatches_stale"]),
        "- NATIVELY_IMPORT_REPORT.md: " + report["historical_review_reconciliation"]["natively_import_report_status"],
        "- Historical matches are not counted as current AI reviews or sign-offs.",
        "",
        "## Twelve security and architecture review areas",
        "",
        "| Area | Candidate files | Evidence-backed | Pending | Coverage | Sign-off |",
        "|---|---:|---:|---:|---:|---|",
    ]
    for name, item in area_items.items():
        lines.append("| " + name + " | " + str(item.get("candidate_file_count", 0)) + " | " + str(item.get("evidence_backed_file_count", 0)) + " | " + str(item.get("pending_file_count", 0)) + " | " + str(item.get("coverage_percent", 0)) + "% | " + ("COMPLETE" if item.get("ai_area_assessment_complete") else "PENDING") + " | " + ("VERIFIED" if item.get("signed_off") else "NOT SIGNED") + " |")
    lines += ["", "## AI-reported findings requiring validation", ""]
    if findings:
        for item in sorted(findings, key=lambda x: ({"CRITICAL": 0, "HIGH": 1, "MEDIUM": 2, "LOW": 3}.get(x["severity"], 4), x["path"]))[:100]:
            lines.append("- **" + item["severity"] + "** " + item["path"] + " — " + item["title"] + " (" + str(item["evidence"]) + ").")
    else:
        lines.append("- No structured findings were extracted from the available AI review documents.")
    lines += ["", "## Final-gate blockers", ""]
    for blocker in gate.get("blockers", [])[:50]:
        lines.append("- " + blocker)
    if len(gate.get("blockers", [])) > 50:
        lines.append("- " + str(len(gate["blockers"]) - 50) + " additional blockers are listed in AUDIT/FINAL_AUDIT_GATE.json.")
    lines += [
        "",
        "## Interpretation and limitations",
        "",
        "- This report distinguishes inventory, static scans, Gemini semantic reviews, format inspection, human review, and final area sign-offs.",
        "- AI findings and static indicators are not confirmed vulnerabilities until validated against the exact source and execution path.",
        "- A blocked gate means required file dispositions, review-area attestations, or other evidence remain incomplete.",
        "- No source code was changed, and no zero-defect guarantee is made.",
        "",
        "Machine-readable evidence: AUDIT/FINAL_AUDIT_REPORT.json",
        "",
    ]
    REPORT_MD.write_text("\n".join(lines), encoding="utf-8")

    roadmap = [
        "# Natively audit repair roadmap",
        "",
        "- Source commit: " + report["source_commit"],
        "- Current gate: " + str(gate.get("status", "UNKNOWN")),
        "- Blockers: " + str(report["blocker_count"]),
        "",
        "## Priority 0 — security-critical validation",
        "",
    ]
    critical = [x for x in findings if x["severity"] in {"CRITICAL", "HIGH"}]
    if critical:
        for item in critical[:100]:
            roadmap.append("- [ ] Validate " + item["path"] + " " + str(item["evidence"]) + ": " + item["title"] + ". " + str(item["recommendation"]))
    else:
        roadmap.append("- [ ] Review all high-risk Electron, IPC, filesystem, process-execution, network, licensing and native-module paths; structured findings are not a substitute for this review.")
    roadmap += ["", "## Priority 1 — complete file-level evidence", ""]
    roadmap.append("- [ ] Complete remaining eligible Gemini semantic reviews for hash-verified text files.")
    roadmap.append("- [ ] Resolve permanent/retryable semantic failures with documented reasons and evidence.")
    roadmap.append("- [ ] Complete deep-format review for all binary, oversized and unresolved files; record parser/tool limitations.")
    roadmap += ["", "## Priority 2 — twelve review-area assessments and sign-offs", ""]
    for name, item in area_items.items():
        roadmap.append("- [ ] " + name + ": " + str(item.get("evidence_backed_file_count", 0)) + "/" + str(item.get("candidate_file_count", 0)) + " candidate files evidence-backed; obtain independent sign-off.")
    roadmap += [
        "",
        "## Priority 3 — validation and final report",
        "",
        "- [ ] Run and record relevant unit, integration, E2E, packaging and security regression tests.",
        "- [ ] Validate all AI-reported findings and close false positives with evidence.",
        "- [ ] Re-run the immutable source hash check and final completion gate.",
        "- [ ] Publish a final report only when all required evidence and sign-offs pass.",
        "",
        "This roadmap is generated from the current evidence snapshot and must be refreshed after each audit batch.",
        "",
    ]
    ROADMAP.write_text("\n".join(roadmap), encoding="utf-8")
    print("audit_report_status=" + status + " ai_findings=" + str(len(findings)) + " gate_blockers=" + str(report["blocker_count"]))


if __name__ == "__main__":
    main()
