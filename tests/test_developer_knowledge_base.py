import csv
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
import importlib.util

SCRIPT = Path(__file__).resolve().parents[1] / "scripts/build_developer_knowledge_base.py"
SPEC = importlib.util.spec_from_file_location("build_developer_knowledge_base", SCRIPT)
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)

class KnowledgeBaseIndexTests(unittest.TestCase):
    def test_builds_all_manifest_rows_and_preserves_status_distinctions(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "AUDIT").mkdir()
            (root / "reports").mkdir()
            (root / "DEVELOPER_KNOWLEDGE_BASE").mkdir()
            with (root / "AUDIT/FILE_AUDIT_MANIFEST.csv").open("w", newline="", encoding="utf-8") as f:
                writer = csv.DictWriter(f, fieldnames=["source_commit","path","sha256","bytes","lines","status","audit_disposition","audit_evidence","file_completion_status","file_completion_evidence"])
                writer.writeheader()
                writer.writerow({"source_commit":"abc","path":"src/a.ts","sha256":"hash-a","status":"STATIC_REVIEWED","audit_disposition":"AI_REVIEWED","audit_evidence":"AUDIT/FILE_REVIEWS/a.md","file_completion_status":"FILE_REVIEW_COMPLETE"})
                writer.writerow({"source_commit":"abc","path":"src/b.bin","sha256":"hash-b","status":"BLOCKED_NON_UTF8"})
            (root / "reports/file_completion_ledger.json").write_text(json.dumps({"files":[{"path":"src/a.ts","status":"FILE_REVIEW_COMPLETE","evidence":"AUDIT/FILE_REVIEWS/a.md","reason":""}]}), encoding="utf-8")
            with patch.object(MODULE, "ROOT", root), patch.object(MODULE, "MANIFEST", root/"AUDIT/FILE_AUDIT_MANIFEST.csv"), patch.object(MODULE, "LEDGER", root/"reports/file_completion_ledger.json"), patch.object(MODULE, "OUT", root/"DEVELOPER_KNOWLEDGE_BASE/FILE_INDEX.csv"), patch.object(MODULE, "SUMMARY", root/"DEVELOPER_KNOWLEDGE_BASE/INDEX_SUMMARY.md"):
                MODULE.main()
            with (root/"DEVELOPER_KNOWLEDGE_BASE/FILE_INDEX.csv").open(newline="", encoding="utf-8") as f:
                rows = list(csv.DictReader(f))
            self.assertEqual(len(rows), 2)
            self.assertEqual(rows[0]["path"], "src/a.ts")
            self.assertEqual(rows[0]["ledger_status"], "FILE_REVIEW_COMPLETE")
            self.assertEqual(rows[1]["knowledge_record_status"], "INDEX_ONLY_NO_SEMANTIC_REVIEW")

    def test_refuses_duplicate_manifest_paths(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "AUDIT").mkdir(); (root / "reports").mkdir(); (root / "DEVELOPER_KNOWLEDGE_BASE").mkdir()
            with (root/"AUDIT/FILE_AUDIT_MANIFEST.csv").open("w", newline="", encoding="utf-8") as f:
                writer=csv.DictWriter(f, fieldnames=["source_commit","path","sha256"]); writer.writeheader()
                writer.writerow({"source_commit":"abc","path":"same.ts","sha256":"x"})
                writer.writerow({"source_commit":"abc","path":"same.ts","sha256":"x"})
            (root/"reports/file_completion_ledger.json").write_text('{"files":[]}', encoding="utf-8")
            with patch.object(MODULE,"ROOT",root), patch.object(MODULE,"MANIFEST",root/"AUDIT/FILE_AUDIT_MANIFEST.csv"), patch.object(MODULE,"LEDGER",root/"reports/file_completion_ledger.json"), patch.object(MODULE,"OUT",root/"DEVELOPER_KNOWLEDGE_BASE/FILE_INDEX.csv"), patch.object(MODULE,"SUMMARY",root/"DEVELOPER_KNOWLEDGE_BASE/INDEX_SUMMARY.md"):
                with self.assertRaises(SystemExit):
                    MODULE.main()

if __name__ == "__main__":
    unittest.main()
