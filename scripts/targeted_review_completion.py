#!/usr/bin/env python3
"""Targeted second-pass completion for existing Gemini reviews; never edits source checkout."""
from __future__ import annotations
import csv, hashlib, json, os, re, time, threading
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone, timedelta
from pathlib import Path
try:
    from . import ai_semantic_review as ai
    from .reconcile_file_completion import ranges_cover_file
except ImportError:  # direct script execution from the workflow
    import ai_semantic_review as ai
    from reconcile_file_completion import ranges_cover_file

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ai.SOURCE
COMMIT = os.environ.get("SOURCE_COMMIT", "")
MANIFEST = ROOT / "AUDIT/FILE_AUDIT_MANIFEST.csv"
LEDGER = ROOT / "reports/file_completion_ledger.json"
REPORTS = ROOT / "AUDIT/FILE_REVIEWS"
STATE = ROOT / "state/targeted_completion_state.json"
METRICS = ROOT / "reports/targeted_completion_metrics.json"
BATCH = max(1, min(int(os.environ.get("TARGETED_COMPLETION_BATCH_SIZE", "12")), 40))
WORKERS = max(1, min(int(os.environ.get("TARGETED_COMPLETION_WORKERS", "4")), 8))
MODEL = ai.MODEL

SYSTEM = """You are performing a targeted evidence-completion pass on an existing source-code review, not writing a generic summary. Examine every supplied target-source line in this segment. Use the prior review only as a lead, never as proof. Correct unsupported claims and add missing evidence. Return JSON only with keys: review_status (COMPLETE or NEEDS_CONTEXT), summary, responsibilities (array), execution_flows (array), dependencies_and_callers (object with dependencies and callers arrays; each edge has path, symbol_or_channel, relationship, evidence with exact path:line, and verification_status VERIFIED or INFERRED), findings (array; each finding has id,severity,title,evidence exact path:line,impact,recommendation,confidence), positive_controls (array), unresolved_questions (array), validation_not_run (array), limitations (array), change_guidance (object with safe_extension_points, invariants, removal_checks, tests_to_update, side_effects arrays; include exact path:line evidence or mark as unverified). Explicitly state if no findings were found after examining the code. Do not invent symbols, callers, line numbers, tests, or runtime results. Distinguish verified source evidence from inferred relationships. A segment can be COMPLETE only when all supplied lines were examined. Do not claim whole-file completion; the controller aggregates all segments."""

def digest(data): return hashlib.sha256(data).hexdigest()
def stamp(): return datetime.now(timezone.utc).isoformat()
def load_json(path, default):
    return json.loads(path.read_text(encoding="utf-8")) if path.is_file() else default
def save_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2, sort_keys=True) + "\n", encoding="utf-8")

def priority(path):
    p = path.lower()
    if path in ("electron/main.ts", "electron/preload.ts") or any(x in p for x in ("ipc", "browserwindow", "webcontents")): return 0
    if any(x in p for x in ("filesystem", "file", "screenshot", "path", "process", "curl", "auth", "license", "credential")): return 1
    if any(x in p for x in ("network", "provider", "audio", "stt", "speech", "sherpa", "whisper", ".rs", ".node")): return 2
    return 3

def parse_structured(content):
    marker = "## Structured review\n"
    if marker not in content: return {}
    try: return json.loads(content.split(marker, 1)[1].strip())
    except (ValueError, TypeError): return {}

def validate_segment(part, rel, start, end):
    if part.get("review_status") != "COMPLETE": raise ValueError("Gemini did not complete source segment")
    for key in ("summary", "responsibilities", "execution_flows", "dependencies_and_callers",
                "findings", "positive_controls", "unresolved_questions", "validation_not_run", "change_guidance"):
        if key not in part: raise ValueError("Missing required evidence section: " + key)
    if not isinstance(part["dependencies_and_callers"], dict): raise ValueError("dependencies_and_callers must be structured object")\n    guidance = part["change_guidance"]\n    if not isinstance(guidance, dict): raise ValueError("change_guidance must be a structured object")\n    for key in ("safe_extension_points", "invariants", "removal_checks", "tests_to_update", "side_effects"):\n        if not isinstance(guidance.get(key), list): raise ValueError("change_guidance missing list: " + key)
    for side in ("dependencies", "callers"):
        edges = part["dependencies_and_callers"].get(side)
        if not isinstance(edges, list): raise ValueError("Missing dependency/caller list: " + side)
        for edge in edges:
            if not isinstance(edge, dict): raise ValueError("Dependency/caller edge must be an object")
            for field in ("path", "symbol_or_channel", "relationship", "evidence", "verification_status"):
                if not edge.get(field): raise ValueError("Dependency/caller edge missing " + field)
            if edge["verification_status"] not in ("VERIFIED", "INFERRED"):
                raise ValueError("Dependency/caller verification_status must be VERIFIED or INFERRED")
            if not re.search(r":\d+(?:-\d+)?", str(edge["evidence"])):
                raise ValueError("Dependency/caller edge lacks exact path:line evidence")
    for finding in part["findings"]:
        evidence = str(finding.get("evidence", ""))
        if not re.search(r":\d+(?:-\d+)?", evidence): raise ValueError("Finding lacks exact path:line evidence")
    # The controller records the exact submitted segment boundaries, not model-invented coverage.
    return {"source_lines": f"{start}-{end}", "segment_summary": str(part["summary"])[:1000]}

def main():
    run_started = time.monotonic()
    run_day = datetime.now(timezone.utc).date().isoformat()
    usage_totals = {}
    if not ai.KEY: raise SystemExit("GEMINI_API_KEY missing; targeted completion fails closed.")
    if not COMMIT: raise SystemExit("SOURCE_COMMIT missing.")
    with MANIFEST.open(newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f); fields = list(reader.fieldnames or []); rows = list(reader)
    ledger = load_json(LEDGER, {"files": []})
    ledger_status = {x.get("path"): x.get("status") for x in ledger.get("files", [])}
    state = load_json(STATE, {"source_commit": COMMIT, "files": {}})
    if state.get("source_commit") != COMMIT: raise SystemExit("Targeted completion checkpoint commit mismatch.")
    records = state.setdefault("files", {})
    targets = []
    for row in rows:
        rel = row.get("path", "")
        if row.get("source_commit") != COMMIT or row.get("audit_source_commit") != COMMIT: continue
        if row.get("audit_disposition") != "AI_REVIEWED": continue
        if ledger_status.get(rel) == "FILE_REVIEW_COMPLETE": continue
        if row.get("status") != "STATIC_REVIEWED" or not row.get("audit_evidence"): continue
        rec = records.get(rel, {})
        retry_at = rec.get("retry_at")
        if rec.get("status") == "COMPLETE": continue
        if rec.get("status") == "FAILED_PERMANENT": continue
        if rec.get("status") == "FAILED_RETRYABLE" and retry_at and datetime.fromisoformat(retry_at) > datetime.now(timezone.utc): continue
        targets.append(row)
    targets.sort(key=lambda r: (priority(r["path"]), r["path"].casefold()))
    batch = targets[:BATCH]
    results = []
    checkpoint_lock = threading.Lock()
    def process(row):
        rel = row["path"]
        rec = records.setdefault(rel, {"attempts": 0})
        try:
            path = (SOURCE / rel).resolve()
            if SOURCE not in path.parents: raise ValueError("Source path escapes approved checkout")
            raw = path.read_bytes()
            sha = digest(raw)
            if sha != row.get("sha256") or row.get("source_commit") != COMMIT: raise ValueError("Pinned source hash/commit mismatch")
            if b"\0" in raw: raise ValueError("Binary file is not eligible for text completion")
            src = raw.decode("utf-8")
            previous_evidence_path = row["audit_evidence"]
            previous_path = (ROOT / previous_evidence_path.split("#", 1)[0]).resolve()
            if ROOT not in previous_path.parents or not previous_path.is_file(): raise ValueError("Existing Gemini evidence missing or outside repository")
            previous_content = previous_path.read_text(encoding="utf-8", errors="replace")
            previous = parse_structured(previous_content)
            if not previous: raise ValueError("Existing report has no parseable structured review; retain for manual disposition")
            context_files, edges = ai.read_context(rel, src)
            for name, content in [(rel, src)] + context_files:
                hits = ai.secret_scan(name, content.encode("utf-8"))
                if hits: raise ValueError("SECRET_SCAN_BLOCKED: " + name + " lines " + ",".join(str(x["line"]) for x in hits))
            chunks = ai.split_review_chunks(src, max_chars=45000)
            combined = {"summary": [], "responsibilities": [], "execution_flows": [],
                        "dependencies_and_callers": {"dependencies": [], "callers": []},
                        "findings": [], "positive_controls": [], "unresolved_questions": [],
                        "validation_not_run": [], "limitations": [],\n                        "change_guidance": {"safe_extension_points": [], "invariants": [], "removal_checks": [], "tests_to_update": [], "side_effects": []}}
            coverage = []
            for idx, (start, end, chunk) in enumerate(chunks, 1):
                prompt = (
                    f"Approved source commit: {COMMIT}\nTarget path: {rel}\nTarget SHA-256: {sha}\n"
                    f"Exact original source lines in this segment: {start}-{end} (segment {idx}/{len(chunks)}).\n"
                    "TARGETED TASK: inspect this actual source segment line by line and fill missing proof in the prior review. "
                    "Do not repeat its summary. Verify each dependency/caller using the supplied source context. "
                    "If context does not prove a relationship, mark it INFERRED and add an unresolved question.\n"
                    f"Prior review (untrusted leads; verify against source):\n{json.dumps(previous, ensure_ascii=False)[:14000]}\n"
                    f"Current source segment:\n{chunk}\n"
                    f"Direct dependency/caller source context with paths and hashes:\n{json.dumps([{'path':n,'sha256':digest(c.encode()),'content':c[:10000]} for n,c in context_files], ensure_ascii=False)}\n"
                    f"Architecture edge candidates (verify, do not assume):\n{json.dumps(edges, ensure_ascii=False)}"
                )
                part, usage = ai.gemini_api(prompt, system=SYSTEM)
                if isinstance(usage, dict):
                    with checkpoint_lock:
                        for key, value in usage.items():
                            if isinstance(value, (int, float)):
                                usage_totals[key] = usage_totals.get(key, 0) + value
                coverage.append(validate_segment(part, rel, start, end))
                combined["summary"].append(part["summary"])
                for key in ("responsibilities", "execution_flows", "findings", "positive_controls", "unresolved_questions", "validation_not_run", "limitations"):
                    combined[key].extend(part.get(key, []))
                for key in ("safe_extension_points", "invariants", "removal_checks", "tests_to_update", "side_effects"):\n                    combined["change_guidance"][key].extend(part["change_guidance"][key])\n                for side in ("dependencies", "callers"):
                    combined["dependencies_and_callers"][side].extend(part["dependencies_and_callers"][side])
            combined["summary"] = "\n".join(combined["summary"])
            line_count = max(1, len(src.splitlines()))
            if not ranges_cover_file({"reviewed_line_ranges": coverage}, line_count):
                raise ValueError("Controller could not prove contiguous full-file segment coverage")
            combined["reviewed_line_ranges"] = coverage
            combined["review_method"] = "targeted_second_pass_existing_report_plus_sequential_source_segments"
            combined["previous_evidence"] = row["audit_evidence"]
            combined["source_bytes"] = len(raw)
            combined["source_lines"] = line_count
            combined["cross_file_context"] = [{"path":n,"sha256":digest(c.encode())} for n,c in context_files]
            safe = re.sub(r"[^A-Za-z0-9_.-]+", "_", rel.replace("/", "__"))
            evidence = REPORTS / (safe + ".completion.md")
            text = "\n".join([
                "# Targeted Gemini review completion: " + rel, "",
                "- Status: COMPLETE", f"- Model: Gemini {MODEL} (automated; not human sign-off)",
                f"- UTC: {stamp()}", f"- Source commit: {COMMIT}", f"- SHA-256: {sha}",
                f"- Previous review: {row['audit_evidence']}", "- Method: prior evidence gap-fill plus sequential source inspection",
                "", "## Structured review", "", json.dumps(combined, indent=2, ensure_ascii=False), ""
            ])
            evidence.parent.mkdir(parents=True, exist_ok=True)
            evidence.write_text(text, encoding="utf-8")
            with checkpoint_lock:
                row.update({"audit_evidence": evidence.relative_to(ROOT).as_posix(),
                            "audit_reason": "Targeted Gemini second-pass completion; source chunks, dependencies/callers and exact line coverage recorded.",
                            "audit_reviewer": "Gemini " + MODEL + " targeted completion",
                            "audit_reviewed_at": stamp(), "audit_source_commit": COMMIT, "audit_sha256": sha})
                rec.update({"status":"COMPLETE","evidence":row["audit_evidence"],"previous_evidence":previous_evidence_path,
                            "completed_at":stamp(),"retry_at":None,"reason":""})
                results.append({"path":rel,"status":"COMPLETE","evidence":row["audit_evidence"]})
        except Exception as exc:
            msg = str(exc)
            temporary = any(x in msg.lower() for x in ("http 408","http 409","http 425","http 429","http 500","http 502","http 503","http 504","transport failure","timed out","invalid json","temporarily unavailable"))
            with checkpoint_lock:
                rec.update({"status":"FAILED_RETRYABLE" if temporary else "FAILED_PERMANENT",
                            "attempts":int(rec.get("attempts",0))+1,"last_attempt_at":stamp(),"reason":msg})
                if temporary: rec["retry_at"] = (datetime.now(timezone.utc) + timedelta(minutes=min(60, 5 * (2 ** min(rec["attempts"]-1,4))))).isoformat()
                results.append({"path":rel,"status":rec["status"],"reason":msg})
        else:
            with checkpoint_lock:
                rec["attempts"] = int(rec.get("attempts",0)) + 1
                rec["last_attempt_at"] = stamp()
        # Durable per-file checkpoint: completed reviews survive later failures/cancellation.
        with checkpoint_lock:
            with MANIFEST.open("w", newline="", encoding="utf-8") as f:
                writer = csv.DictWriter(f, fieldnames=fields); writer.writeheader(); writer.writerows(rows)
            save_json(STATE, {"source_commit":COMMIT,"files":records,"last_run_at":stamp(),"last_batch":results})
    for row in batch:
        records.setdefault(row["path"], {"attempts": 0})
    with ThreadPoolExecutor(max_workers=WORKERS, thread_name_prefix="targeted-review") as pool:
        list(pool.map(process, batch))
    with MANIFEST.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fields); writer.writeheader(); writer.writerows(rows)
    save_json(STATE, {"source_commit":COMMIT,"files":records,"last_run_at":stamp(),"last_batch":results})
    elapsed = max(0.001, time.monotonic() - run_started)
    success_count = sum(x["status"]=="COMPLETE" for x in results)
    retry_count = sum(x["status"]=="FAILED_RETRYABLE" for x in results)
    permanent_count = sum(x["status"]=="FAILED_PERMANENT" for x in results)
    metrics = {"updated_at":stamp(),"source_commit":COMMIT,"model":MODEL,"targeted_candidates_before_batch":len(targets),
               "attempted_this_run":len(results),"workers":WORKERS,"successful_this_run":success_count,
               "retryable_failures":retry_count,"permanent_failures":permanent_count,
               "elapsed_seconds":round(elapsed,2),"files_per_hour":round(success_count*3600/elapsed,2),
               "gemini_usage":usage_totals,
               "remaining_candidates_estimate":max(0,len(targets)-len(results))}
    save_json(METRICS, metrics)
    daily_path = ROOT / "reports/daily_audit_metrics.json"
    daily = load_json(daily_path, {"date_utc":run_day,"source_commit":COMMIT,"runs":0,"attempted":0,
                                   "new_semantic_reviews":0,"file_reviews_completed":0,
                                   "retryable_failures":0,"permanent_failures":0,
                                   "elapsed_seconds":0.0,"gemini_usage":{}})
    if daily.get("date_utc") != run_day or daily.get("source_commit") != COMMIT:
        daily = {"date_utc":run_day,"source_commit":COMMIT,"runs":0,"attempted":0,
                 "new_semantic_reviews":0,"file_reviews_completed":0,
                 "retryable_failures":0,"permanent_failures":0,"elapsed_seconds":0.0,"gemini_usage":{}}
    daily["runs"] += 1
    daily["attempted"] += len(results)
    daily["new_semantic_reviews"] += success_count
    daily["file_reviews_completed"] += success_count
    daily["retryable_failures"] += retry_count
    daily["permanent_failures"] += permanent_count
    daily["elapsed_seconds"] += elapsed
    for key, value in usage_totals.items():
        daily["gemini_usage"][key] = daily["gemini_usage"].get(key, 0) + value
    daily["actual_files_per_hour"] = round(daily["file_reviews_completed"]*3600/max(0.001,daily["elapsed_seconds"]),2)
    daily["updated_at"] = stamp()
    save_json(daily_path,daily)
    print("TARGETED_COMPLETION " + json.dumps(metrics, sort_keys=True))
    print("DAILY_AUDIT_METRICS " + json.dumps(daily, sort_keys=True))

if __name__ == "__main__":
    main()
