#!/usr/bin/env python3
"""Hash-bound OpenAI semantic review for the pinned Natively source snapshot."""
from __future__ import annotations
import concurrent.futures, csv, hashlib, json, os, re, time, urllib.error, urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
SOURCE=Path(os.environ.get("SOURCE_DIR","source/natively-source/Natively Source Code")).resolve()
COMMIT=os.environ.get("SOURCE_COMMIT","")
KEY=os.environ.get("OPENAI_API_KEY","")
MODEL=os.environ.get("OPENAI_MODEL","gpt-4.1-mini")
BATCH=max(1,min(int(os.environ.get("SEMANTIC_BATCH_SIZE","5")),8))
WORKERS=max(1,min(int(os.environ.get("SEMANTIC_WORKERS","5")),8))
MANIFEST=ROOT/"AUDIT/FILE_AUDIT_MANIFEST.csv"
QUEUE=ROOT/"AUDIT/REVIEW_QUEUE.csv"
REPORTS=ROOT/"AUDIT/FILE_REVIEWS"
STATE=ROOT/"state/semantic_review_state.json"
ARCH=ROOT/"reports/architecture_evidence.json"
IMPORT=re.compile(r"""(?:\bimport\s+(?:[^'"]+?\s+from\s+)?|\bexport\s+[^'"]+?\s+from\s+)['"]([^'"]+)['"]|\brequire\s*\(\s*['"]([^'"]+)['"]\s*\)""")
SYSTEM="""Act as a senior secure-code reviewer. Review the complete supplied target file and available direct dependency context. Return JSON only with keys review_status (COMPLETE or NEEDS_CONTEXT), summary, responsibilities, execution_flows, dependencies_and_callers, findings, positive_controls, unresolved_questions, validation_not_run, reviewed_line_ranges, limitations. Findings must contain id,severity,title,evidence (exact path:line),impact,recommendation,confidence. Never invent evidence or claim tests ran. Distinguish inferred edges from verified ones. COMPLETE means full target text was examined, not runtime validation or app-wide sign-off."""

def digest(b): return hashlib.sha256(b).hexdigest()
def stamp(): return datetime.now(timezone.utc).isoformat()
def load(p,d): return json.loads(p.read_text()) if p.exists() else d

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

def api(prompt):
    body={"model":MODEL,"store":False,"input":[{"role":"system","content":[{"type":"input_text","text":SYSTEM}]},{"role":"user","content":[{"type":"input_text","text":prompt}]}],"text":{"format":{"type":"json_object"}}}
    req=urllib.request.Request("https://api.openai.com/v1/responses",data=json.dumps(body).encode(),headers={"Authorization":"Bearer "+KEY,"Content-Type":"application/json"})
    for n in range(4):
        try:
            with urllib.request.urlopen(req,timeout=180) as r: data=json.loads(r.read())
            out=data.get("output_text")
            if not out:
                out=next(c["text"] for item in data.get("output",[]) for c in item.get("content",[]) if c.get("type")=="output_text")
            return json.loads(out)
        except urllib.error.HTTPError as e:
            msg=e.read().decode(errors="replace")[:1500]
            if e.code in (429,500,502,503,504) and n<3: time.sleep(2**(n+1)); continue
            raise RuntimeError(f"OpenAI HTTP {e.code}: {msg}")
        except (urllib.error.URLError,TimeoutError) as e:
            if n<3: time.sleep(2**(n+1)); continue
            raise RuntimeError(str(e))
    raise RuntimeError("API retries exhausted")

def review(row):
    rel=row["path"]; raw=(SOURCE/rel).read_bytes()
    if digest(raw)!=row.get("sha256") or row.get("source_commit")!=COMMIT: raise ValueError("pinned commit/hash mismatch")
    if b"\0" in raw: raise ValueError("binary file: format-specific review required")
    src=raw.decode("utf-8")
    if len(src)>90000: raise ValueError("file exceeds 90k characters; chunked review required")
    context=[]
    for dep in imports(rel,src):
        try:
            b=(SOURCE/dep).read_bytes()
            if b"\0" not in b: context.append({"path":dep,"sha256":digest(b),"content":b.decode("utf-8")[:14000]})
        except Exception as e: context.append({"path":dep,"unavailable":str(e)})
    arch=load(ARCH,{})
    candidate_edges=[e for e in arch.get("candidate_call_edges",[]) if e.get("from")==rel or e.get("to")==rel][:80]
    related=[]
    for edge in candidate_edges:
        other=edge.get("from") if edge.get("to")==rel else edge.get("to")
        if other and other!=rel and other not in related: related.append(other)
    callers=[]
    for other in related[:4]:
        try:
            b=(SOURCE/other).read_bytes()
            if b"\\0" not in b: callers.append({"path":other,"sha256":digest(b),"content":b.decode("utf-8")[:12000]})
        except Exception as e: callers.append({"path":other,"unavailable":str(e)})
    prompt=(f"Approved source commit: {COMMIT}\\nTarget path: {rel}\\nTarget SHA-256: {digest(raw)}"
      f"\\nComplete target file:\\n{src}\\nDirect relative import context (may be truncated):\\n{json.dumps(context,ensure_ascii=False)}"
      f"\\nPotential caller/callee source context from heuristic architecture edges (verify each edge):\\n{json.dumps(callers,ensure_ascii=False)}"
      f"\\nHeuristic architecture edge candidates (verify against source):\\n{json.dumps(candidate_edges,ensure_ascii=False)}")
    result=api(prompt)
    status=result.get("review_status")
    if status not in ("COMPLETE","NEEDS_CONTEXT"): raise ValueError("invalid model review_status")
    if status=="COMPLETE" and (not result.get("summary") or not result.get("reviewed_line_ranges")): raise ValueError("review lacks completeness evidence")
    safe=re.sub(r"[^A-Za-z0-9_.-]+","_",rel.replace("/","__"))
    path=REPORTS/(safe+".md")
    lines=["# AI semantic review: "+rel,"",f"- Status: {status}",f"- Model: {MODEL} (automated; not human sign-off)",f"- UTC: {stamp()}",f"- Source commit: {COMMIT}",f"- SHA-256: {digest(raw)}",f"- Bytes: {len(raw)}",f"- Lines: {len(src.splitlines())}","","## Structured review","",json.dumps(result,indent=2,ensure_ascii=False)]
    path.parent.mkdir(parents=True,exist_ok=True); path.write_text("\n".join(lines)+"\n",encoding="utf-8")
    return {"path":rel,"status":status,"sha256":digest(raw),"evidence":path.relative_to(ROOT).as_posix(),"reviewed_at":stamp(),"error":""}

def main():
    if not KEY:
        print("WARNING: OPENAI_API_KEY secret missing; semantic review skipped. Existing inventory/static stages continue.")
        return
    if not COMMIT: raise SystemExit("SOURCE_COMMIT missing.")
    with MANIFEST.open(newline="",encoding="utf-8") as f: rows=list(csv.DictReader(f))
    fields=list(rows[0].keys()); by={r["path"]:r for r in rows}
    with QUEUE.open(newline="",encoding="utf-8") as f: q=list(csv.DictReader(f))
    state=load(STATE,{"schema":1,"source_commit":COMMIT,"completed":[],"failed":[]})
    if state.get("source_commit")!=COMMIT: raise SystemExit("checkpoint commit mismatch; manual reconciliation required")
    done=set(state.get("completed",[]))
    batch=[x for x in q if x.get("review_status")=="PENDING" and x.get("path") in by and x["path"] not in done][:BATCH]
    results=[]
    with concurrent.futures.ThreadPoolExecutor(max_workers=WORKERS) as pool:
        fs={pool.submit(review,by[x["path"]]):x["path"] for x in batch}
        for f in concurrent.futures.as_completed(fs):
            try: results.append(f.result())
            except Exception as e: results.append({"path":fs[f],"status":"FAILED","error":str(e)})
    for x in results:
        if x["status"]=="COMPLETE":
            by[x["path"]].update({"audit_disposition":"AI_REVIEWED","audit_evidence":x["evidence"],"audit_reason":"Complete-file AI semantic review; runtime/human validation remains separate.","audit_reviewer":"OpenAI "+MODEL,"audit_reviewed_at":x["reviewed_at"],"audit_source_commit":COMMIT,"audit_sha256":x["sha256"]})
            done.add(x["path"])
        else: state.setdefault("failed",[]).append({"path":x["path"],"status":x["status"],"error":x.get("error","")})
    with MANIFEST.open("w",newline="",encoding="utf-8") as f:
        w=csv.DictWriter(f,fieldnames=fields); w.writeheader(); w.writerows(rows)
    state.update({"source_commit":COMMIT,"completed":sorted(done),"last_run_at":stamp(),"last_batch":results})
    STATE.parent.mkdir(parents=True,exist_ok=True); STATE.write_text(json.dumps(state,indent=2)+"\n")
    print(f"AI semantic reviews complete={sum(r.get('audit_disposition')=='AI_REVIEWED' for r in rows)} batch={len(results)}")
    for x in results: print(x["status"],x["path"],x.get("error",""))

if __name__=="__main__": main()
