#!/usr/bin/env python3
"""Assign every inventoried file to an explicit format-appropriate review queue.

This classifies work only. It never marks a file reviewed, safe, excluded, or audited.
"""
from __future__ import annotations
import csv, json
from collections import Counter
from pathlib import Path
from datetime import datetime, timezone

MANIFEST = Path("AUDIT/FILE_AUDIT_MANIFEST.csv")
REPORT = Path("reports/file_review_queues.json")
TRACKER = Path("AUDIT/MASTER_AUDIT_TRACKER.md")
COMMIT = __import__("os").environ.get("SOURCE_COMMIT", "")

SOURCE = {".ts",".tsx",".js",".jsx",".mjs",".cjs",".py",".rs",".go",".java",".kt",".swift",".c",".cc",".cpp",".h",".hpp",".cs",".rb",".php",".sh",".ps1"}
DOCS = {".md",".mdx",".txt",".rst",".adoc",".pdf",".doc",".docx",".rtf"}
CONFIG = {".json",".jsonc",".yaml",".yml",".toml",".ini",".conf",".config",".xml",".plist",".env",".properties",".lock"}
DEPENDENCY = {"package.json","package-lock.json","pnpm-lock.yaml","pnpm-workspace.yaml","yarn.lock","Cargo.toml","Cargo.lock","go.mod","go.sum","requirements.txt","requirements-dev.txt","pyproject.toml","Pipfile","Pipfile.lock","poetry.lock","composer.json","composer.lock","Gemfile","Gemfile.lock","pom.xml","build.gradle","build.gradle.kts"}
ASSETS = {".png",".jpg",".jpeg",".gif",".webp",".ico",".icns",".svg",".woff",".woff2",".ttf",".otf"}
MODELS = {".onnx",".pt",".pth",".safetensors",".gguf",".tflite",".pb"}
MEDIA = {".mp4",".mov",".mkv",".webm",".mp3",".wav",".flac",".aac"}
ARCHIVES = {".zip",".7z",".tar",".gz",".tgz",".rar",".bz2",".xz",".zst"}
NATIVE = {".exe",".dll",".so",".dylib",".node",".rlib",".rmeta",".a",".lib",".pdb"}

def classify(path: str) -> tuple[str,str]:
    name = Path(path).name
    ext = Path(path).suffix.lower()
    if name in DEPENDENCY:
        return "dependency_manifest", "dependency"
    if ext in SOURCE:
        return "source_code", "source"
    if ext in DOCS:
        return "documents", "document"
    if ext in CONFIG or name.startswith(".env"):
        return "configuration", "configuration"
    if ext in MODELS:
        return "model_artifact", "binary"
    if ext in NATIVE:
        return "native_binary", "binary"
    if ext in ASSETS:
        return "visual_asset", "asset"
    if ext in MEDIA:
        return "media_asset", "asset"
    if ext in ARCHIVES:
        return "archive", "archive"
    return "unclassified", "unknown"

def main():
    if not COMMIT:
        raise SystemExit("SOURCE_COMMIT is required.")
    with MANIFEST.open(newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        fields, rows = list(reader.fieldnames or []), list(reader)
    for field in ("format_category","format_queue","format_disposition","format_reason"):
        if field not in fields:
            fields.append(field)
    counts = Counter()
    for row in rows:
        if row.get("source_commit") != COMMIT:
            row["format_category"] = "source_commit_mismatch"
            row["format_queue"] = "revalidation"
            row["format_disposition"] = "PENDING_REVALIDATION"
            row["format_reason"] = "Inventory row is not bound to the approved source commit."
        else:
            queue, category = classify(row.get("path",""))
            row["format_category"], row["format_queue"] = category, queue
            prior = row.get("format_disposition","")
            if prior not in {"FORMAT_REVIEW_COMPLETE","EXCLUDED_WITH_REASON"}:
                row["format_disposition"] = "PENDING_FORMAT_REVIEW"
                row["format_reason"] = "Queued for format-appropriate inspection; classification is not review evidence."
        counts[row["format_queue"]] += 1
    MANIFEST.parent.mkdir(parents=True, exist_ok=True)
    with MANIFEST.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)
    result = {"source_commit":COMMIT,"generated_at_utc":datetime.now(timezone.utc).isoformat(),
              "total_files":len(rows),"queue_counts":dict(sorted(counts.items())),
              "completed_dispositions":sum(r.get("format_disposition") in {"FORMAT_REVIEW_COMPLETE","EXCLUDED_WITH_REASON"} for r in rows),
              "pending_dispositions":sum(r.get("format_disposition") not in {"FORMAT_REVIEW_COMPLETE","EXCLUDED_WITH_REASON"} for r in rows),
              "rule":"Queue assignment is classification only; no file is marked reviewed or audited."}
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text(json.dumps(result,indent=2,sort_keys=True)+"\n",encoding="utf-8")
    if TRACKER.exists():
        text=TRACKER.read_text(encoding="utf-8").split("\n## Format-specific file queues\n",1)[0]
        section=["","## Format-specific file queues","","- Total inventoried files: "+str(len(rows)),
                 "- Pending format dispositions: "+str(result["pending_dispositions"]),
                 "- Completed format dispositions: "+str(result["completed_dispositions"]),
                 "- Queue assignment is not semantic review, safety validation, or audit sign-off.","",
                 "### Queue counts",""]
        section.extend("- "+k+": "+str(v) for k,v in sorted(counts.items()))
        TRACKER.write_text(text+"\n"+"\n".join(section)+"\n",encoding="utf-8")
    print("FILE_REVIEW_QUEUES "+json.dumps(result,sort_keys=True))

if __name__ == "__main__":
    main()
