#!/usr/bin/env python3
"""Hash-bound Gemini semantic review with fail-closed secret screening and resumable retries."""
from __future__ import annotations
import concurrent.futures, csv, hashlib, json, os, re, time, urllib.error, urllib.request
from datetime import datetime, timezone, timedelta
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
SOURCE=Path(os.environ.get("SOURCE_DIR","source/natively-source/Natively Source Code")).resolve()
COMMIT=os.environ.get("SOURCE_COMMIT","")
KEY=os.environ.get("GEMINI_API_KEY","")
MODEL=os.environ.get("GEMINI_MODEL","gemini-3.5-flash-lite")
BATCH=max(1,min(int(os.environ.get("SEMANTIC_BATCH_SIZE","12")),12))
WORKERS=max(1,min(int(os.environ.get("SEMANTIC_WORKERS","8")),8))
MAX_RETRIES=max(1,min(int(os.environ.get("SEMANTIC_MAX_RETRIES","4")),6))
RETRY_BASE=max(30,int(os.environ.get("SEMANTIC_RETRY_BASE_SECONDS","300")))
MANIFEST=ROOT/"AUDIT/FILE_AUDIT_MANIFEST.csv"
QUEUE=ROOT/"AUDIT/REVIEW_QUEUE.csv"
REPORTS=ROOT/"AUDIT/FILE_REVIEWS"
STATE=ROOT/"state/semantic_review_state.json"
METRICS=ROOT/"reports/semantic_review_metrics.json"
ARCH=ROOT/"reports/architecture_evidence.json"
IMPORT=re.compile(r"""(?:\bimport\s+(?:[^'"]+?\s+from\s+)?|\bexport\s+[^'"]+?\s+from\s+)['"]([^'"]+)['"]|\brequire\s*\(\s*['"]([^'"]+)['"]\s*\)""")
# Conservative, fail-closed detector. Any hit blocks transmission and requires manual review.
SECRET_PATTERNS=[
 ("PRIVATE_KEY",re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH |DSA )?PRIVATE KEY-----")),
 ("GITHUB_TOKEN",re.compile(r"\bgh[pousr]_[A-Za-z0-9]{20,}\b")),
 ("AWS_ACCESS_KEY",re.compile(r"\bAKIA[0-9A-Z]{16}\b")),
 ("GOOGLE_API_KEY",re.compile(r"\bAIza[0-9A-Za-z_-]{30,}\b")),
 ("OPENAI_KEY",re.compile(r"\bsk-(?:proj-)?[A-Za-z0-9_-]{20,}\b")),
 ("SLACK_TOKEN",re.compile(r"\bxox[baprs]-[0-9A-Za-z-]{10,}\b")),
 ("GENERIC_SECRET_ASSIGNMENT",re.compile(r"(?i)\b(?:api[_-]?key|access[_-]?token|client[_-]?secret|password|passwd|secret)\b\s*[:=]\s*['\"][^'\"]{8,}['\"]")),
]
SYSTEM="""Act as a senior secure-code reviewer. Review the complete supplied target file and available direct dependency/caller context. Return JSON only with keys review_status (COMPLETE or NEEDS_CONTEXT), summary, responsibilities, execution_flows, dependencies_and_callers, findings, positive_controls, unresolved_questions, validation_not_run, reviewed_line_ranges, limitations. Findings must contain id,severity,title,evidence (exact path:line),impact,recommendation,confidence. Never invent evidence or claim tests ran. Distinguish inferred edges from verified ones. COMPLETE means full target text was examined, not runtime validation or app-wide sign-off."""

def digest(b): return hashlib.sha256(b).hexdigest()
def stamp(): return datetime.now(timezone.utc).isoformat()
def now(): return datetime.now(timezone.utc)
def load(p,d): return json.loads(p.read_text()) if p.exists() else d
def save(p,obj):
    p.parent.mkdir(parents=True,exist_ok=True); p.write_text(json.dumps(obj,indent=2)+"\n",encoding="utf-8")

def secret_scan(path, raw):
    text=raw.decode("utf-8",errors="replace")
    hits=[]
    for name,pattern in SECRET_PATTERNS:
        for m in pattern.finditer(text):
            matched=m.group(0)
            if name=="GENERIC_SECRET_ASSIGNMENT" and re.search(r"(?i)(YOUR_|CHANGEME|PLACEHOLDER|EXAMPLE|DUMMY|REPLACE_ME)",matched):
                continue
            line=text.count("\n",0,m.start())+1
            hits.append({"type":name,"line":line})
            if len(hits)>=20: return hits
    return hits

def imports(rel,src):
    out=[]
    for m in IMPORT.finditer(src):
        spec=m.group(1) or m.group(2)
        if not spec.startswith("."): continue
        base=Path(rel).parent/spec
        opts=[base.with_suffix(s) for s in (".ts",".tsx",".js",".jsx",".mjs",".cjs",".py",".rs")]
        opts += [base/("index"+s) for s in (".ts",".tsx",".js",".jsx")]
        for p in opts:
            if (SOURCE/p).is_file() and p.as_posix() not in out:
                out.append(p.as_posix()); break
    return out[:4]

def gemini_api(prompt, system=SYSTEM):
    url=f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent"
    body={"systemInstruction":{"parts":[{"text":system}]},"contents":[{"role":"user","parts":[{"text":prompt}]}],
          "generationConfig":{"responseMimeType":"application/json","temperature":0.1,"maxOutputTokens":8192}}
    req=urllib.request.Request(url,data=json.dumps(body).encode(),headers={"x-goog-api-key":KEY,"Content-Type":"application/json"})
    for attempt in range(MAX_RETRIES):
        try:
            with urllib.request.urlopen(req,timeout=240) as response: data=json.loads(response.read())
            candidates=data.get("candidates",[])
            if not candidates: raise RuntimeError("Gemini returned no candidates (possibly safety-blocked)")
            parts=candidates[0].get("content",{}).get("parts",[])
            out="".join(p.get("text","") for p in parts)
            if not out: raise RuntimeError("Gemini returned empty text")
            return json.loads(out),data.get("usageMetadata",{})
        except urllib.error.HTTPError as e:
            msg=e.read().decode(errors="replace")[:1000]
            temporary=e.code in (408,409,425,429,500,502,503,504)
            if temporary and attempt<MAX_RETRIES-1:
                delay=min(120,30*(2**attempt))
                retry_match=re.search(r"retryDelay[^0-9]*([0-9]+)s",msg)
                if retry_match: delay=max(delay,int(retry_match.group(1)))
                time.sleep(delay); continue
            raise RuntimeError(f"Gemini HTTP {e.code}: {msg}") from e
        except (urllib.error.URLError,TimeoutError,ConnectionError) as e:
            if attempt<MAX_RETRIES-1:
                time.sleep(min(120,30*(2**attempt))); continue
            raise RuntimeError(f"Gemini transport failure: {e}") from e
        except json.JSONDecodeError as e:
            if attempt<MAX_RETRIES-1:
                time.sleep(min(60,10*(attempt+1))); continue
            raise RuntimeError(f"Gemini returned invalid JSON: {e}") from e
    raise RuntimeError("Gemini retry budget exhausted")

def read_context(rel, src):
    files=[]
    for dep in imports(rel,src):
        try:
            b=(SOURCE/dep).read_bytes()
            if b"\0" not in b: files.append((dep,b.decode("utf-8")))
        except Exception:
            pass
    arch=load(ARCH,{})
    edges=[e for e in arch.get("candidate_call_edges",[]) if e.get("from")==rel or e.get("to")==rel][:80]
    related=[]
    for edge in edges:
        other=edge.get("from") if edge.get("to")==rel else edge.get("to")
        if other and other!=rel and other not in related: related.append(other)
    for other in related[:4]:
        try:
            b=(SOURCE/other).read_bytes()
            if b"\0" not in b: files.append((other,b.decode("utf-8")))
        except Exception:
            pass
    return files,edges

def is_recoverable_legacy_failure(reason: str) -> bool:
    """Retry old oversized-file failures now that sequential chunk review is supported."""
    return "chunked review required" in (reason or "").lower()


def split_review_chunks(src, max_chars=60000):
    """Split large UTF-8 text into complete-line chunks with stable 1-based line ranges."""
    chunks=[]
    current=[]
    current_chars=0
    start_line=1
    line_no=0
    for line in src.splitlines(keepends=True):
        line_no += 1
        if len(line) > max_chars:
            raise ValueError(f"single source line {line_no} exceeds chunk limit; format-aware review required")
        if current and current_chars + len(line) > max_chars:
            chunks.append((start_line, line_no - 1, "".join(current)))
            current=[]
            current_chars=0
            start_line=line_no
        current.append(line)
        current_chars += len(line)
    if current:
        chunks.append((start_line, line_no, "".join(current)))
    return chunks or [(1, 1, src)]


def review(row):
    rel=row["path"]
    p=(SOURCE/rel).resolve()
    if SOURCE not in p.parents: raise ValueError("path escapes approved source directory")
    raw=p.read_bytes()
    if digest(raw)!=row.get("sha256") or row.get("source_commit")!=COMMIT: raise ValueError("pinned commit/hash mismatch")
    if b"\0" in raw: raise ValueError("binary file: format-specific review required")
    src=raw.decode("utf-8")
    chunks=split_review_chunks(src) if len(src)>90000 else [(1, max(1,len(src.splitlines())), src)]
    contexts,edges=read_context(rel,src)
    scan_inputs=[(rel,raw)]+[(name,content.encode("utf-8")) for name,content in contexts]
    findings=[]
    for name,data in scan_inputs:
        hits=secret_scan(name,data)
        if hits: findings.append({"path":name,"matches":hits})
    if findings:
        return {"path":rel,"status":"FAILED_PERMANENT","reason":"SECRET_SCAN_BLOCKED: possible credential material detected; no source content sent to Gemini","secret_hits":findings}
    context=[{"path":name,"sha256":digest(content.encode("utf-8")),"content":content[:14000]} for name,content in contexts]
    callers=[x for x in context if x["path"] not in imports(rel,src)]
    chunk_results=[]
    for index,(first_line,last_line,chunk_text) in enumerate(chunks,1):
        chunk_system=SYSTEM
        if len(chunks)>1:
            chunk_system += "\nThis is one segment of a larger file. Review ONLY the supplied segment and context. Return COMPLETE only if this segment was fully examined; do not claim whole-file or runtime validation."
        prompt=(f"Approved source commit: {COMMIT}\nTarget path: {rel}\nTarget SHA-256: {digest(raw)}"
          f"\nSegment {index}/{len(chunks)}; original file lines {first_line}-{last_line}."
          f"\nTarget source segment:\n{chunk_text}\nDirect dependency context (may be truncated):\n{json.dumps(context,ensure_ascii=False)}"
          f"\nPotential caller/callee source context from heuristic architecture edges (verify each edge):\n{json.dumps(callers,ensure_ascii=False)}"
          f"\nHeuristic architecture edge candidates (verify against source):\n{json.dumps(edges,ensure_ascii=False)}")
        part,usage=gemini_api(prompt,system=chunk_system)
        status=part.get("review_status")
        if status not in ("COMPLETE","NEEDS_CONTEXT"): raise ValueError("invalid model review_status")
        if status!="COMPLETE": raise ValueError(f"segment {index}/{len(chunks)} needs additional context; file not marked audited")
        if not part.get("summary") or not part.get("reviewed_line_ranges"): raise ValueError(f"segment {index}/{len(chunks)} lacks completeness evidence")
        chunk_results.append((part,usage,first_line,last_line))
    result={
      "review_status":"COMPLETE",
      "summary":"\n".join(f"Segment {i}: {part.get('summary','')}" for i,(part,_,_,_) in enumerate(chunk_results,1)),
      "responsibilities":[x for part,_,_,_ in chunk_results for x in part.get("responsibilities",[])],
      "execution_flows":[x for part,_,_,_ in chunk_results for x in part.get("execution_flows",[])],
      "dependencies_and_callers":[x for part,_,_,_ in chunk_results for x in part.get("dependencies_and_callers",[])],
      "findings":[x for part,_,_,_ in chunk_results for x in part.get("findings",[])],
      "positive_controls":[x for part,_,_,_ in chunk_results for x in part.get("positive_controls",[])],
      "unresolved_questions":[x for part,_,_,_ in chunk_results for x in part.get("unresolved_questions",[])],
      "validation_not_run":[x for part,_,_,_ in chunk_results for x in part.get("validation_not_run",[])],
      "reviewed_line_ranges":[{"chunk":i,"source_lines":f"{first}-{last}","model_ranges":part.get("reviewed_line_ranges",[])} for i,(part,_,first,last) in enumerate(chunk_results,1)],
      "limitations":[x for part,_,_,_ in chunk_results for x in part.get("limitations",[])]
    }
    if len(chunks)>1:
        result["limitations"].append(f"Large file reviewed in {len(chunks)} sequential chunks; each chunk completed. Runtime and human validation remain separate.")
    usage=[u for _,u,_,_ in chunk_results]
    safe=re.sub(r"[^A-Za-z0-9_.-]+","_",rel.replace("/","__"))
    path=REPORTS/(safe+".md")
    lines=["# AI semantic review: "+rel,"",f"- Status: {status}",f"- Model: Gemini {MODEL} (automated; not human sign-off)",f"- UTC: {stamp()}",f"- Source commit: {COMMIT}",f"- SHA-256: {digest(raw)}",f"- Bytes: {len(raw)}",f"- Lines: {len(src.splitlines())}","","## Structured review","",json.dumps(result,indent=2,ensure_ascii=False)]
    path.parent.mkdir(parents=True,exist_ok=True); path.write_text("\n".join(lines)+"\n",encoding="utf-8")
    return {"path":rel,"status":status,"sha256":digest(raw),"evidence":path.relative_to(ROOT).as_posix(),"reviewed_at":stamp(),"usage":usage,"reason":""}

def main():
    if not KEY: raise SystemExit("GEMINI_API_KEY secret missing; semantic stage fails closed (no file marked audited).")
    if not COMMIT: raise SystemExit("SOURCE_COMMIT missing.")
    with MANIFEST.open(newline="",encoding="utf-8") as f: rows=list(csv.DictReader(f))
    fields=list(rows[0].keys()); by={r["path"]:r for r in rows}
    with QUEUE.open(newline="",encoding="utf-8") as f: q=list(csv.DictReader(f))
    qfields=list(q[0].keys()) if q else ["priority","path","source_commit","sha256","bytes","lines","static_status","audit_disposition","audit_evidence","review_status","review_reason"]
    state=load(STATE,{"schema":2,"source_commit":COMMIT,"files":{},"success_timestamps":[]})
    if state.get("source_commit")!=COMMIT: raise SystemExit("checkpoint commit mismatch; manual reconciliation required")
    records=state.setdefault("files",{})
    completed=set(state.get("completed",[]))
    now_dt=now()
    eligible=[]
    for item in q:
        path=item.get("path","")
        if path not in by or item.get("audit_disposition") in {"AI_REVIEWED", "HUMAN_REVIEWED", "FORMAT_REVIEWED", "EXCLUDED_WITH_REASON"} or path in completed: continue
        # Gemini semantic review is limited to hash-verified UTF-8 text files.
        # Binary/non-UTF8/oversized items are handled by the format-review pipeline.
        if item.get("static_status") != "STATIC_REVIEWED": continue
        rec=records.get(path,{})
        status=rec.get("status","PENDING")
        retry_at=rec.get("retry_at")
        if status=="FAILED_PERMANENT" and is_recoverable_legacy_failure(rec.get("reason","")):
            rec.update({"status":"PENDING","reason":"Requeued: current reviewer supports sequential chunk review for oversized text files.","retry_at":None})
            status="PENDING"
        if status=="FAILED_PERMANENT": continue
        if status=="FAILED_RETRYABLE" and retry_at and datetime.fromisoformat(retry_at)>now_dt: continue
        if status in {"PENDING", "FAILED_RETRYABLE"}: eligible.append(item)
    batch=eligible[:BATCH]
    started=time.monotonic()
    results=[]
    with concurrent.futures.ThreadPoolExecutor(max_workers=WORKERS) as pool:
        fs={pool.submit(review,by[x["path"]]):x["path"] for x in batch}
        for f in concurrent.futures.as_completed(fs):
            path=fs[f]
            try: results.append(f.result())
            except Exception as e:
                msg=str(e); temporary=any(t in msg.lower() for t in ("http 408","http 409","http 425","http 429","http 500","http 502","http 503","http 504","transport failure","timed out","temporarily unavailable","connection reset","invalid json"))
                results.append({"path":path,"status":"FAILED_RETRYABLE" if temporary else "FAILED_PERMANENT","reason":msg})
    success_times=state.setdefault("success_timestamps",[])
    for result in results:
        path=result["path"]; status=result["status"]; rec=records.setdefault(path,{"attempts":0})
        rec["attempts"]=int(rec.get("attempts",0))+1; rec["last_attempt_at"]=stamp(); rec["status"]=status
        rec["reason"]=result.get("reason","")
        if status=="COMPLETE":
            by[path].update({"audit_disposition":"AI_REVIEWED","audit_evidence":result["evidence"],"audit_reason":"Complete-file Gemini semantic review; runtime/human validation remains separate.","audit_reviewer":"Gemini "+MODEL,"audit_reviewed_at":result["reviewed_at"],"audit_source_commit":COMMIT,"audit_sha256":result["sha256"]})
            rec.update({"status":"COMPLETED","reason":"","evidence":result["evidence"],"completed_at":result["reviewed_at"]})
            completed.add(path); success_times.append(result["reviewed_at"])
        elif status=="NEEDS_CONTEXT":
            rec.update({"status":"FAILED_PERMANENT","reason":"Model returned NEEDS_CONTEXT; additional dependency/caller context required; not marked audited."})
        elif status=="FAILED_RETRYABLE":
            delay=min(3600,RETRY_BASE*(2**min(rec["attempts"]-1,4)))
            rec["retry_at"]=(now()+timedelta(seconds=delay)).isoformat()
        else:
            rec["retry_at"]=None
        for item in q:
            if item.get("path")==path:
                item["review_status"]=rec["status"]
                item["review_reason"]=rec.get("reason","") or ("Completed with evidence "+rec.get("evidence",""))
                if "retry_at" in rec and rec.get("retry_at"): item["review_reason"]+=f"; retry_after={rec['retry_at']}"
                break
    with MANIFEST.open("w",newline="",encoding="utf-8") as f:
        w=csv.DictWriter(f,fieldnames=fields); w.writeheader(); w.writerows(rows)
    with QUEUE.open("w",newline="",encoding="utf-8") as f:
        w=csv.DictWriter(f,fieldnames=qfields); w.writeheader(); w.writerows(q)
    cutoff=(now()-timedelta(hours=1)).isoformat()
    recent=[x for x in success_times if x>=cutoff]
    elapsed=max(1.0,(now()-datetime.fromisoformat(min(success_times))).total_seconds()/3600) if success_times else 0.0
    metrics={"updated_at":stamp(),"source_commit":COMMIT,"provider":"Gemini","model":MODEL,"successful_reviews_last_60_minutes":len(recent),"successful_reviews_per_hour_rolling_60m":len(recent),"gemini_successful_reviews_total":len(success_times),"all_provider_completed_reviews_preserved":len(completed),"average_gemini_successful_reviews_per_hour_since_first_success":round(len(success_times)/elapsed,2) if elapsed else 0,"attempted_this_run":len(results),"successful_this_run":sum(x["status"]=="COMPLETE" for x in results),"retryable_failures":sum(x["status"]=="FAILED_RETRYABLE" for x in results),"permanent_failures":sum(x["status"] in ("FAILED_PERMANENT","NEEDS_CONTEXT") for x in results),"elapsed_seconds":round(time.monotonic()-started,2)}
    save(STATE,{"schema":2,"source_commit":COMMIT,"completed":sorted(completed),"files":records,"success_timestamps":success_times,"last_run_at":stamp(),"last_batch":results})
    save(METRICS,metrics)
    print("Gemini semantic batch:",json.dumps(metrics,sort_keys=True))
    for x in results: print(x["status"],x["path"],x.get("reason",""))
    print("Gemini semantic reviews complete:",len(completed),"rolling successful reviews/hour:",len(recent))

if __name__=="__main__": main()
