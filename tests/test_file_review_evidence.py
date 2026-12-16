import csv
import hashlib
import importlib.util
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def load_module(name, relative_path):
    spec = importlib.util.spec_from_file_location(name, ROOT / relative_path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class FileReviewEvidenceTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.source = self.root / "source"
        self.source.mkdir()
        self.file = self.source / "electron" / "main.ts"
        self.file.parent.mkdir()
        self.file.write_text("export const main = true;\n", encoding="utf-8")
        self.digest = hashlib.sha256(self.file.read_bytes()).hexdigest()
        self.commit = "e28476ffbeb21698f44a8eaa726e90ba803cc84d"
        self.batch = load_module("audit_batch_under_test", "scripts/audit_batch.py")
        self.batch.SOURCE = self.source
        self.batch.MANIFEST = self.root / "FILE_AUDIT_MANIFEST.csv"
        self.batch.TRACKER = self.root / "MASTER_AUDIT_TRACKER.md"

    def tearDown(self):
        self.tmp.cleanup()

    def write_prior_manifest(self, commit=None, digest=None):
        fields = [
            "source_commit", "path", "sha256", "bytes", "lines", "status",
            "reviewed_at", "notes", "audit_disposition", "audit_evidence",
            "audit_reason", "audit_reviewer", "audit_reviewed_at",
            "audit_source_commit", "audit_sha256",
        ]
        row = [
            self.commit, "electron/main.ts", self.digest, "26", "1",
            "STATIC_REVIEWED", "2026-12-16T00:00:00Z", "",
            "AI_REVIEWED", "AUDIT/FILE_REVIEWS/electron_main_ts.md", "",
            "ChatGPT GPT-6", "2026-12-16T12:00:00Z",
            commit if commit is not None else self.commit,
            digest if digest is not None else self.digest,
        ]
        with self.batch.MANIFEST.open("w", newline="", encoding="utf-8") as handle:
            writer = csv.writer(handle)
            writer.writerow(fields)
            writer.writerow(row)

    def run_writer(self):
        self.batch.write_tracker(
            [self.file],
            {"electron/main.ts": {
                "sha256": self.digest, "bytes": self.file.stat().st_size,
                "lines": 1, "status": "STATIC_REVIEWED", "reviewed_at": "now",
                "notes": [],
            }},
            self.commit,
            {"next_index": 1, "last_batch_start": 0, "last_batch_end": 1,
             "last_run_at": "now", "inventory_complete": False},
            {"items": []},
        )

    def test_preserves_ai_review_when_source_commit_and_hash_match(self):
        self.write_prior_manifest()
        self.run_writer()
        with self.batch.MANIFEST.open(newline="", encoding="utf-8") as handle:
            row = next(csv.DictReader(handle))
        self.assertEqual(row["audit_disposition"], "AI_REVIEWED")
        self.assertEqual(row["audit_evidence"], "AUDIT/FILE_REVIEWS/electron_main_ts.md")
        self.assertEqual(row["audit_source_commit"], self.commit)
        self.assertEqual(row["audit_sha256"], self.digest)

    def test_clears_review_when_source_commit_is_stale(self):
        self.write_prior_manifest(commit="old-commit")
        self.run_writer()
        with self.batch.MANIFEST.open(newline="", encoding="utf-8") as handle:
            row = next(csv.DictReader(handle))
        self.assertEqual(row["audit_disposition"], "")
        self.assertEqual(row["audit_evidence"], "")

    def test_clears_review_when_file_hash_changes(self):
        self.write_prior_manifest(digest="0" * 64)
        self.run_writer()
        with self.batch.MANIFEST.open(newline="", encoding="utf-8") as handle:
            row = next(csv.DictReader(handle))
        self.assertEqual(row["audit_disposition"], "")
        self.assertEqual(row["audit_evidence"], "")

    def test_ai_reviewed_is_distinct_from_human_reviewed_in_gate(self):
        gate = load_module("audit_gate_under_test", "scripts/audit_completion_gate.py")
        self.assertIn("AI_REVIEWED", gate.ALLOWED_DISPOSITIONS)
        self.assertIn("HUMAN_REVIEWED", gate.ALLOWED_DISPOSITIONS)


if __name__ == "__main__":
    unittest.main()
