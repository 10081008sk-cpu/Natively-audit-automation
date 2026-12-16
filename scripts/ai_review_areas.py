#!/usr/bin/env python3
"""Gemini cross-file assessments for the twelve audit areas, gated on complete file evidence."""
from __future__ import annotations

import json
import os
import hashlib
from datetime import timedelta
from datetime import datetime, timezone
from pathlib import Path

try:
    from ai_semantic_review import gemini_api
except ModuleNotFoundError:
    from scripts.ai_semantic_review import gemini_api

ROOT = Path(__file__).resolve().parents[1]
COVERAGE = ROOT / "AUDIT/REVIEW_AREA_COVERAGE.json"
FORMAT_STATE = ROOT / "state/format_aware_state.json"
DEEP_FORMAT_STATE = ROOT / "state/deep_format_review_state.json"
STATE = ROOT / "state/area_review_state.json"
OUTPUT = ROOT / "AUDIT/REVIEW_AREA_ASSESSMENTS"
MODEL = os.environ.get("GEMINI_MODEL", "gemini-3.5-flash-lite")
BATCH_SIZE = max(1, min(int(os.environ.get("AREA_REVIEW_BATCH_SIZE", "1")), 2))
MAX_PROMPT_CHARS = 150000

AREA_SYSTEM = """You are an independent senior application-security and architecture auditor. Assess one review area using only the supplied hash-bound file-review evidence and format-review metadata. Do not claim source code, runtime behavior, or tests were inspected unless the supplied evidence proves it. Identify cross-file trust-boundary failures, inconsistent validation, missing caller/callee checks, and unverified assumptions. Return JSON only with keys assessment_status (COMPLETE or NEEDS_CONTEXT), area, summary, cross_file_flows, controls_confirmed, findings, unresolved_gaps, tests_not_run, evidence_limitations, reviewed_file_count. Findings must include severity, title, exact path:line evidence when available, impact, recommendation, and confidence. Never invent line numbers or evidence. COMPLETE means the supplied evidence set was reviewed as a whole; it is not a human sign-off or a claim of zero defects."""


def load_json(path: Path, default=None):
    if not path.is_file():
        return default if default is not None else {}
    return json.loads(path.read_text(encoding="utf-8"))


def compact_review(path: Path, evidence_path: Path) -> dict:
    result = {"evidence_path": evidence_path}
    content = path.read_text(encoding="utf-8")
    marker = "## Structured review\n"
    if marker in content:
        payload = json.loads(content.split(marker, 1)[1].strip())
        dependencies = payload.get("dependencies_and_callers", {})
        if isinstance(dependencies, dict):
            dependencies = {
                "dependencies": dependencies.get("dependencies", [])[:10],
                "callers": dependencies.get("callers", [])[:10],
            }
        elif isinstance(dependencies, list):
            dependencies = dependencies[:10]
        else:
            dependencies = {"unparsed": str(dependencies)[:500]}
        result.update({
            "summary": str(payload.get("summary", ""))[:1200],
            "responsibilities": payload.get("responsibilities", [])[:8],
            "execution_flows": payload.get("execution_flows", [])[:8],
            "dependencies_and_callers": dependencies,
            "findings": payload.get("findings", [])[:20],
            "unresolved_questions": payload.get("unresolved_questions", [])[:10],
            "validation_not_run": payload.get("validation_not_run", [])[:10],
            "limitations": payload.get("limitations", [])[:10],
        })
    else:
        result["summary"] = content[:4000]
        result["limitations"] = ["Review evidence is unstructured; full evidence text was bounded."]
    return result


def main() -> None:
    if not os.environ.get("GEMINI_API_KEY"):
        raise SystemExit("GEMINI_API_KEY is missing; area assessment remains pending.")
    coverage = load_json(COVERAGE)
    if not coverage.get("source_commit"):
        raise SystemExit("Review-area coverage matrix is missing or has no source commit.")
    format_state = load_json(FORMAT_STATE, {}).get("records", {})
    deep_format = load_json(DEEP_FORMAT_STATE, {}).get("records", {})
    state = load_json(STATE, {"source_commit": coverage["source_commit"], "attempted": {}, "completed": []})
    if state.get("source_commit") != coverage["source_commit"]:
        raise SystemExit("Area assessment checkpoint source commit mismatch.")
    attempted = state.setdefault("attempted", {})
    completed = set(state.get("completed", []))
    ready = []
    for area, item in coverage.get("areas", {}).items():
        if item.get("ready_for_ai_area_assessment") and area not in completed:
            prior = load_json(OUTPUT / (area + ".json"))
            if prior.get("source_commit") == coverage["source_commit"] and prior.get("assessment_status") == "COMPLETE":
                completed.add(area)
                continue
            fingerprint = hashlib.sha256(json.dumps([
                (x.get("path"), x.get("sha256"), x.get("disposition"), x.get("evidence"))
                for x in item.get("candidate_files", [])
            ], sort_keys=True).encode("utf-8")).hexdigest()
            previous = attempted.get(area, {})
            retry_at = previous.get("retry_at")
            if previous.get("fingerprint") == fingerprint and previous.get("status") == "NEEDS_CONTEXT":
                continue
            if previous.get("fingerprint") == fingerprint and previous.get("status") == "FAILED_RETRYABLE" and retry_at:
                if datetime.fromisoformat(retry_at) > datetime.now(timezone.utc):
                    continue
            item["_fingerprint"] = fingerprint
            ready.append((area, item))
    batch = ready[:BATCH_SIZE]
    if not batch:
        state["completed"] = sorted(completed)
        state["last_run_at"] = datetime.now(timezone.utc).isoformat()
        STATE.parent.mkdir(parents=True, exist_ok=True)
        STATE.write_text(json.dumps(state, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        print("ai_area_assessments_ready=0 completed=" + str(len(completed)) + "/12; waiting for complete file evidence")
        return

    OUTPUT.mkdir(parents=True, exist_ok=True)
    for area, item in batch:
        evidence_set = []
        unresolved_evidence = []
        for candidate in item.get("candidate_files", []):
            rel = candidate.get("path", "")
            disposition = candidate.get("disposition", "")
            evidence_ref = candidate.get("evidence", "")
            record = {
                "path": rel,
                "sha256": candidate.get("sha256", ""),
                "disposition": disposition,
                "audit_reason": candidate.get("reason", ""),
                "evidence_reference": evidence_ref,
            }
            if disposition == "AI_REVIEWED" and evidence_ref:
                review_path = (ROOT / evidence_ref.split("#", 1)[0]).resolve()
                if review_path.is_relative_to(ROOT) and review_path.is_file():
                    try:
                        record["review"] = compact_review(review_path, evidence_ref)
                    except Exception as exc:
                        unresolved_evidence.append({"path": rel, "reason": "AI review evidence could not be parsed: " + type(exc).__name__})
                else:
                    unresolved_evidence.append({"path": rel, "reason": "AI review evidence file missing"})
            elif disposition == "FORMAT_REVIEWED":
                record["format_review"] = format_state.get(rel, {})
                record["deep_format_review"] = deep_format.get(rel, {})
            evidence_set.append(record)

        prompt_payload = {
            "source_commit": coverage["source_commit"],
            "review_area": area,
            "area_description": item.get("description", ""),
            "candidate_file_count": item.get("candidate_file_count", 0),
            "evidence_backed_file_count": item.get("evidence_backed_file_count", 0),
            "files": evidence_set,
            "evidence_parse_gaps": unresolved_evidence,
            "instruction": "Review all supplied candidate files and their evidence. Distinguish confirmed controls from assumptions and identify cross-file gaps.",
        }
        prompt = json.dumps(prompt_payload, ensure_ascii=False, separators=(",", ":"))
        if len(prompt) > MAX_PROMPT_CHARS:
            # Bound prompt size while retaining every path/hash and a short per-file summary.
            compact = []
            for record in evidence_set:
                review = record.get("review", {})
                compact.append({
                    "path": record.get("path"),
                    "sha256": record.get("sha256"),
                    "disposition": record.get("disposition"),
                    "summary": str(review.get("summary", ""))[:180],
                    "findings": review.get("findings", [])[:3],
                    "dependencies_and_callers": review.get("dependencies_and_callers", [])[:3],
                    "format": record.get("format_review", {}).get("format", ""),
                    "format_status": record.get("format_review", {}).get("status", ""),
                })
            prompt_payload["files"] = compact
            prompt_payload["instruction"] += " The per-file summaries were compressed for context limits; explicitly list any limitation this creates."
            prompt = json.dumps(prompt_payload, ensure_ascii=False, separators=(",", ":"))
        if len(prompt) > MAX_PROMPT_CHARS:
            attempted[area] = {"status": "NEEDS_CONTEXT", "reason": "Evidence set exceeds safe Gemini prompt bound.", "at": datetime.now(timezone.utc).isoformat(), "fingerprint": item.get("_fingerprint")}
            continue

        try:
            result, usage = gemini_api(prompt, system=AREA_SYSTEM)
        except Exception as exc:
            attempted[area] = {
                "status": "FAILED_RETRYABLE",
                "reason": type(exc).__name__,
                "at": datetime.now(timezone.utc).isoformat(),
                "retry_at": (datetime.now(timezone.utc) + timedelta(minutes=15)).isoformat(),
                "fingerprint": item.get("_fingerprint"),
            }
            continue
        if not isinstance(result, dict):
            result = {"summary": "Gemini did not return a JSON object.", "unresolved_gaps": ["Invalid model response type."]}
        assessment_status = result.get("assessment_status")
        if assessment_status not in {"COMPLETE", "NEEDS_CONTEXT"} or not result.get("summary"):
            assessment_status = "NEEDS_CONTEXT"
            result = {"summary": "Gemini did not return complete structured area evidence.", "unresolved_gaps": ["Invalid or incomplete model response."]}
        gaps = result.get("unresolved_gaps", [])
        if not isinstance(gaps, list):
            gaps = [str(gaps)]
        if result.get("reviewed_file_count") != len(evidence_set) or unresolved_evidence:
            assessment_status = "NEEDS_CONTEXT"
            gaps.append("The model did not verify every candidate file or one or more review evidence documents could not be parsed.")
        result["unresolved_gaps"] = gaps
        result["assessment_status"] = assessment_status
        report = {
            "schema_version": 1,
            "area": area,
            "source_commit": coverage["source_commit"],
            "model": MODEL,
            "provider": "Gemini",
            "assessment_status": assessment_status,
            "generated_at_utc": datetime.now(timezone.utc).isoformat(),
            "candidate_file_count": item.get("candidate_file_count", 0),
            "evidence_backed_file_count": item.get("evidence_backed_file_count", 0),
            "reviewed_file_count": result.get("reviewed_file_count", 0),
            "evidence_files": [
                {"path": x.get("path"), "sha256": x.get("sha256"), "evidence": x.get("evidence_reference")}
                for x in evidence_set
            ],
            "assessment": result,
            "usage_metadata": usage,
            "limitations": [
                "Automated area-level synthesis of existing file-review evidence; it does not replace a human sign-off.",
                "The assessment inherits all limitations of its underlying file reviews and static/format evidence.",
                "No source code is modified and no binary is executed.",
            ],
        }
        out = OUTPUT / (area + ".json")
        out.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        md = [
            "# AI review-area assessment: " + area,
            "",
            "- Status: " + assessment_status,
            "- Source commit: " + coverage["source_commit"],
            "- Model: Gemini " + MODEL + " (automated; not human sign-off)",
            "- Candidate files: " + str(item.get("candidate_file_count", 0)),
            "- Evidence-backed files: " + str(item.get("evidence_backed_file_count", 0)),
            "- Generated (UTC): " + report["generated_at_utc"],
            "",
            "## Assessment",
            "",
            json.dumps(result, indent=2, ensure_ascii=False),
            "",
            "## Evidence",
            "",
        ]
        md.extend("- " + x["path"] + " — SHA-256 " + x["sha256"] for x in report["evidence_files"])
        md += ["", "This is automated AI synthesis, not human sign-off or runtime validation.", ""]
        (OUTPUT / (area + ".md")).write_text("\n".join(md), encoding="utf-8")
        attempted[area] = {"status": assessment_status, "at": report["generated_at_utc"], "evidence_count": len(evidence_set), "fingerprint": item.get("_fingerprint")}
        if assessment_status == "COMPLETE":
            completed.add(area)

    state["completed"] = sorted(completed)
    state["last_run_at"] = datetime.now(timezone.utc).isoformat()
    STATE.parent.mkdir(parents=True, exist_ok=True)
    STATE.write_text(json.dumps(state, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print("ai_area_assessments_completed=" + str(len(completed)) + "/12 attempted_this_run=" + str(len(batch)))


if __name__ == "__main__":
    main()
