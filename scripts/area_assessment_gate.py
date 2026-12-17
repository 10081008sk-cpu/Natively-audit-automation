#!/usr/bin/env python3
"""Run cross-area Gemini assessment only after enough new file reviews accumulate."""
from __future__ import annotations

import json
import os
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
METRICS = ROOT / "reports/targeted_completion_metrics.json"
STATE = ROOT / "state/area_assessment_trigger.json"
THRESHOLD = max(1, int(os.environ.get("AREA_REVIEW_NEW_FILES_THRESHOLD", "40")))


def load(path: Path) -> dict:
    if not path.is_file():
        return {}
    return json.loads(path.read_text(encoding="utf-8"))


def save(value: dict) -> None:
    STATE.parent.mkdir(parents=True, exist_ok=True)
    STATE.write_text(json.dumps(value, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def main() -> int:
    metrics = load(METRICS)
    commit = os.environ.get("SOURCE_COMMIT", "")
    if not commit or metrics.get("source_commit") != commit:
        raise SystemExit("Targeted metrics missing or bound to a different source commit.")
    state = load(STATE)
    if state.get("source_commit") not in (None, commit):
        state = {"source_commit": commit, "new_file_completions": 0}
    accumulated = int(state.get("new_file_completions", 0)) + int(metrics.get("successful_this_run", 0))
    state.update({
        "source_commit": commit,
        "new_file_completions": accumulated,
        "threshold": THRESHOLD,
        "updated_at": datetime.now(timezone.utc).isoformat(),
    })
    if accumulated < THRESHOLD:
        save(state)
        print(f"AREA_ASSESSMENT_DEFERRED accumulated={accumulated}/{THRESHOLD}")
        return 0

    print(f"AREA_ASSESSMENT_TRIGGERED accumulated={accumulated}; running evidence-gated area assessment")
    result = subprocess.run([sys.executable, str(ROOT / "scripts/ai_review_areas.py")], cwd=ROOT)
    if result.returncode != 0:
        save(state)
        return result.returncode
    state["new_file_completions"] = 0
    state["last_assessment_trigger_at"] = datetime.now(timezone.utc).isoformat()
    save(state)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
