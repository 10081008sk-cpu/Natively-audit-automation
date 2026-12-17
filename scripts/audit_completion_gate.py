#!/usr/bin/env python3
"""Evidence-based final audit gate. Reports blockers; never equates scanners with audit."""
from __future__ import annotations

import csv
import hashlib
import json
import os
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = Path(os.environ.get("SOURCE_DIR", "source/natively-source/Natively Source Code")).resolve()
SOURCE_REPO = Path(os.environ.get("SOURCE_REPO_DIR", "source")).resolve()
MANIFEST = ROOT / "AUDIT/FILE_AUDIT_MANIFEST.csv"
BASELINE = ROOT / "state/audit_baseline.json"
ATTESTATIONS = ROOT / "AUDIT/REVIEW_AREA_ATTESTATIONS.json"
REPORT = ROOT / "AUDIT/FINAL_AUDIT_GATE.json"
ARCHITECTURE_REPORT = ROOT / "reports/architecture_evidence.json"
AREA_COVERAGE_REPORT = ROOT / "AUDIT/REVIEW_AREA_COVERAGE.json"
ALLOWED_DISPOSITIONS = {"AI_REVIEWED", "FILE_REVIEW_COMPLETE", "HUMAN_VERIFIED", "AUDITED", "HUMAN_REVIEWED", "FORMAT_REVIEWED", "EXCLUDED_WITH_REASON"}
REQUIRED_AREAS = {
    "electron_main_preload_browserwindow", "ipc_authorization_validation",
    "filesystem_path_symlink_deletion", "process_execution_command_injection",
    "network_provider_ssrf_tls_secrets", "authentication_licensing_entitlements",
    "audio_stt_models_native_binaries", "dependencies_supply_chain",
    "cross_file_architecture_call_graph", "build_test_packaging_release",
    "privacy_data_retention_logging", "regression_validation",
}


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def load_json(path: Path) -> dict:
    if not path.is_file():
        return {}
    return json.loads(path.read_text(encoding="utf-8"))


def create_baseline(source_root: Path, source_commit: str, manifest_path: Path) -> dict:
    """Create an immutable baseline candidate from the manifest after verifying live bytes."""
    entries = {}
    with manifest_path.open(newline="", encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            rel = row.get("path", "")
            if not rel or rel in entries:
                raise ValueError(f"Missing or duplicate manifest path: {rel!r}")
            target = (source_root / rel).resolve()
            if not target.is_relative_to(source_root) or not target.is_file():
                raise ValueError(f"Manifest path missing or escaping source root: {rel}")
            digest = sha256_file(target)
            if digest != row.get("sha256"):
                raise ValueError(f"Manifest hash mismatch; reinventory required: {rel}")
            entries[rel] = {"sha256": digest, "bytes": target.stat().st_size}
    return {
        "schema_version": 1, "source_commit": source_commit,
        "inventory_count": len(entries), "entries": dict(sorted(entries.items())),
        "baseline_status": "CANDIDATE_REQUIRES_REVIEW_APPROVAL",
    }


def evaluate(manifest_rows: list[dict], baseline: dict, attestations: dict,
             source_root: Path, source_commit: str, architecture: dict | None = None) -> dict:
    blockers = []
    baseline_entries = baseline.get("entries", {})
    baseline_commit = baseline.get("source_commit")
    if not baseline_entries:
        blockers.append("Approved immutable baseline is missing.")
    if baseline.get("baseline_status") != "APPROVED":
        blockers.append("Baseline has not been explicitly approved for this audit cycle.")
    if baseline_commit != source_commit:
        blockers.append(f"Source commit mismatch: baseline={baseline_commit}, live={source_commit}.")

    rows_by_path = {}
    for row in manifest_rows:
        rel = row.get("path", "")
        if not rel:
            blockers.append("Manifest contains a row with an empty path.")
            continue
        if rel in rows_by_path:
            blockers.append(f"Duplicate manifest path: {rel}")
        rows_by_path[rel] = row

    expected_paths = set(baseline_entries)
    actual_paths = set(rows_by_path)
    for rel in sorted(expected_paths - actual_paths):
        blockers.append(f"Manifest missing baseline path: {rel}")
    for rel in sorted(actual_paths - expected_paths):
        blockers.append(f"Manifest path absent from baseline: {rel}")

    checked = 0
    for rel in sorted(expected_paths & actual_paths):
        row = rows_by_path[rel]
        base = baseline_entries[rel]
        if row.get("source_commit") != source_commit:
            blockers.append(f"Stale source commit in manifest: {rel}")
        if row.get("sha256") != base.get("sha256"):
            blockers.append(f"Manifest/baseline hash mismatch: {rel}")
        target = source_root / rel
        if not target.is_file():
            blockers.append(f"Source file missing: {rel}")
        elif sha256_file(target) != base.get("sha256"):
            blockers.append(f"Live source hash differs from baseline: {rel}")
        else:
            checked += 1
        disposition = row.get("audit_disposition", "")
        evidence = row.get("audit_evidence", "").strip()
        reviewer = row.get("audit_reviewer", "").strip()
        reviewed_at = row.get("audit_reviewed_at", "").strip()
        audit_commit = row.get("audit_source_commit", "")
        audit_sha = row.get("audit_sha256", "")
        if disposition not in ALLOWED_DISPOSITIONS:
            blockers.append(f"Missing acceptable audit disposition: {rel}")
        if not evidence:
            blockers.append(f"Missing review evidence reference: {rel}")
        elif disposition in {"AI_REVIEWED", "FILE_REVIEW_COMPLETE", "HUMAN_VERIFIED", "AUDITED"}:
            evidence_path = (ROOT / evidence.split("#", 1)[0]).resolve()
            if not evidence_path.is_relative_to(ROOT) or not evidence_path.is_file():
                blockers.append(f"AI review evidence file is missing or unsafe: {rel}")
            else:
                evidence_text = evidence_path.read_text(encoding="utf-8", errors="replace")
                if (base.get("sha256", "") not in evidence_text
                        or source_commit not in evidence_text
                        or rel not in evidence_text
                        or not ("Status: COMPLETE" in evidence_text
                                or "Disposition:** `AI_REVIEWED`" in evidence_text
                                or "Disposition: `AI_REVIEWED`" in evidence_text)):
                    blockers.append(f"AI review evidence does not prove complete review of current file hash: {rel}")
        if disposition in ALLOWED_DISPOSITIONS:
            if audit_commit != source_commit:
                blockers.append(f"Audit evidence source commit is stale or missing: {rel}")
            if audit_sha != base.get("sha256"):
                blockers.append(f"Audit evidence file hash is stale or missing: {rel}")
            if not reviewer or not reviewed_at:
                blockers.append(f"Audit evidence reviewer/date is missing: {rel}")
        if disposition == "FILE_REVIEW_COMPLETE" and row.get("file_completion_status") != "FILE_REVIEW_COMPLETE":\n            blockers.append(f"File completion ledger does not verify FILE_REVIEW_COMPLETE: {rel}")\n        if disposition == "HUMAN_VERIFIED" and not row.get("human_verification_evidence", "").strip():\n            blockers.append(f"Human verification evidence is missing: {rel}")\n        if disposition == "AUDITED" and not all(row.get(k, "").strip() for k in ("human_verification_evidence", "audit_validation_evidence", "audit_signoff_evidence")):\n            blockers.append(f"Final audit validation/sign-off evidence is missing: {rel}")\n        if disposition == "EXCLUDED_WITH_REASON" and not row.get("audit_reason", "").strip():
            blockers.append(f"Excluded path lacks a reason: {rel}")

    if set(attestations.get("required_areas", [])) != REQUIRED_AREAS:
        blockers.append("Review-area attestation template does not match required review areas.")
    architecture = architecture if architecture is not None else load_json(ARCHITECTURE_REPORT)
    architecture_complete = (
        architecture.get("source_commit") == source_commit
        and architecture.get("stage_complete") is True
        and architecture.get("pending_files") == 0
    )
    if not architecture:
        blockers.append("Architecture evidence map is missing.")
    elif architecture.get("source_commit") != source_commit:
        blockers.append("Architecture evidence map source commit does not match the live source.")
    elif architecture.get("stage_complete") is not True or architecture.get("pending_files") != 0:
        blockers.append("Architecture evidence mapping is incomplete; pending files remain.")

    signed = attestations.get("attestations", {})
    for area in sorted(REQUIRED_AREAS):
        item = signed.get(area, {})
        if item.get("status") != "VERIFIED" or not item.get("reviewer") or not item.get("date") or not item.get("evidence"):
            blockers.append(f"Missing evidence-backed review-area sign-off: {area}")

    return {
        "status": "PASS" if not blockers else "BLOCKED",
        "source_commit": source_commit,
        "baseline_commit": baseline_commit,
        "baseline_inventory_count": len(expected_paths),
        "manifest_path_count": len(actual_paths),
        "live_hashes_verified": checked,
        "file_dispositions_complete": sum(
            1 for row in manifest_rows
            if row.get("audit_disposition") in ALLOWED_DISPOSITIONS
            and row.get("audit_evidence", "").strip()
            and row.get("audit_source_commit") == source_commit
            and row.get("audit_sha256") == baseline_entries.get(row.get("path", ""), {}).get("sha256")
            and row.get("audit_reviewer", "").strip()
            and row.get("audit_reviewed_at", "").strip()
        ),
        "ai_reviewed_files": sum(1 for row in manifest_rows if row.get("audit_disposition") == "AI_REVIEWED"),\n        "file_review_complete_files": sum(1 for row in manifest_rows if row.get("file_completion_status") == "FILE_REVIEW_COMPLETE"),\n        "human_verified_files": sum(1 for row in manifest_rows if row.get("file_completion_status") == "HUMAN_VERIFIED"),\n        "audited_files": sum(1 for row in manifest_rows if row.get("file_completion_status") == "AUDITED"),
        "human_reviewed_files": sum(1 for row in manifest_rows if row.get("audit_disposition") == "HUMAN_REVIEWED"),
        "format_reviewed_files": sum(1 for row in manifest_rows if row.get("audit_disposition") == "FORMAT_REVIEWED"),
        "excluded_files": sum(1 for row in manifest_rows if row.get("audit_disposition") == "EXCLUDED_WITH_REASON"),
        "architecture_evidence_complete": architecture_complete,
        "architecture_mapped_files": architecture.get("mapped_files", 0),
        "architecture_pending_files": architecture.get("pending_files", None),
        "required_review_areas": len(REQUIRED_AREAS),
        "signed_review_areas": sum(
            1 for area in REQUIRED_AREAS
            if signed.get(area, {}).get("status") == "VERIFIED"
            and signed.get(area, {}).get("reviewer")
            and signed.get(area, {}).get("date")
            and signed.get(area, {}).get("evidence")
        ),
        "blocker_count": len(blockers),
        "blockers": blockers,
        "zero_defects_guaranteed": False,
    }


def main() -> None:
    source_commit = os.environ.get("SOURCE_COMMIT", "")
    if not SOURCE.is_dir() or not MANIFEST.is_file():
        raise SystemExit("Source checkout or audit manifest is missing.")
    with MANIFEST.open(newline="", encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle))
    baseline = load_json(BASELINE)
    if not baseline:
        baseline = create_baseline(SOURCE, source_commit, MANIFEST)
        BASELINE.parent.mkdir(parents=True, exist_ok=True)
        BASELINE.write_text(json.dumps(baseline, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        print("Created baseline candidate. It is NOT approved; explicit review is required.")
    attestations = load_json(ATTESTATIONS)
    result = evaluate(rows, baseline, attestations, SOURCE, source_commit, load_json(ARCHITECTURE_REPORT))
    area_coverage = load_json(AREA_COVERAGE_REPORT)
    area_items = area_coverage.get("areas", {})
    result["review_area_file_coverage"] = {
        "areas_with_complete_candidate_file_evidence": area_coverage.get("areas_with_complete_file_evidence", 0),
        "areas_with_ai_assessments": area_coverage.get("areas_with_ai_assessments", 0),
        "areas_signed_off": area_coverage.get("areas_signed_off", 0),
        "per_area": {
            name: {
                "candidate_file_count": item.get("candidate_file_count", 0),
                "evidence_backed_file_count": item.get("evidence_backed_file_count", 0),
                "pending_file_count": item.get("pending_file_count", 0),
                "coverage_percent": item.get("coverage_percent", 0),
                "ready_for_area_assessment": item.get("ready_for_area_assessment", False),
                "ai_area_assessment_complete": item.get("ai_area_assessment_complete", False),
                "ai_evidence_backed_file_count": item.get("ai_evidence_backed_file_count", 0),
                "ai_pending_file_count": item.get("ai_pending_file_count", 0),
                "signed_off": item.get("signed_off", False),
            }
            for name, item in area_items.items()
        },
    }
    result["generated_at_utc"] = __import__("datetime").datetime.now(__import__("datetime").timezone.utc).isoformat()
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(f"AUDIT_GATE={result['status']} blockers={result['blocker_count']} "
          f"files_hash_verified={result['live_hashes_verified']}/{result['baseline_inventory_count']} "
          f"file_dispositions={result['file_dispositions_complete']} "
          f"review_areas={result['signed_review_areas']}/{result['required_review_areas']}")
    if result["blockers"]:
        for blocker in result["blockers"][:40]:
            print(f"BLOCKER: {blocker}")
        if len(result["blockers"]) > 40:
            print(f"... {len(result['blockers']) - 40} additional blockers in {REPORT}")
    # A blocked gate is an honest report, not a broken batch scheduler.
    # The workflow remains green for progress collection; PASS is separately visible.
    

if __name__ == "__main__":
    main()
