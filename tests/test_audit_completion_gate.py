import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from scripts.audit_completion_gate import REQUIRED_AREAS, evaluate


class CompletionGateTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.source = Path(self.temp.name)
        (self.source / "a.txt").write_text("example", encoding="utf-8")
        self.digest = __import__("hashlib").sha256(b"example").hexdigest()
        self.baseline = {
            "source_commit": "abc123",
            "baseline_status": "APPROVED",
            "entries": {"a.txt": {"sha256": self.digest}},
        }
        self.row = {
            "path": "a.txt", "source_commit": "abc123", "sha256": self.digest,
            "audit_disposition": "HUMAN_REVIEWED", "audit_evidence": "review.md#L1-L4",
            "audit_reviewer": "reviewer", "audit_reviewed_at": "2026-12-16T12:00:00Z",
            "audit_source_commit": "abc123", "audit_sha256": self.digest,
        }
        self.architecture = {
            "source_commit": "abc123", "stage_complete": True,
            "pending_files": 0, "mapped_files": 1,
        }
        self.attestations = {
            "required_areas": sorted(REQUIRED_AREAS),
            "attestations": {
                area: {"status": "VERIFIED", "reviewer": "reviewer",
                       "date": "2026-12-15", "evidence": "review.md"}
                for area in REQUIRED_AREAS
            },
        }

    def tearDown(self):
        self.temp.cleanup()

    def test_complete_evidence_passes(self):
        result = evaluate([self.row], self.baseline, self.attestations, self.source, "abc123", self.architecture)
        self.assertEqual(result["status"], "PASS")
        self.assertEqual(result["blocker_count"], 0)

    def test_ai_reviewed_files_are_counted_separately(self):
        # AI_REVIEWED must point to a real report proving the exact source
        # commit, path, SHA-256, and complete-review status.
        report = self.source / "review.md"
        report.write_text(
            f"Source commit: abc123\\nPath: a.txt\\nSHA-256: {self.digest}\\nStatus: COMPLETE\\n",
            encoding="utf-8",
        )
        row = dict(
            self.row,
            audit_disposition="AI_REVIEWED",
            audit_reviewer="Gemini",
            audit_evidence="review.md#L1-L4",
        )
        with patch("scripts.audit_completion_gate.ROOT", self.source):
            result = evaluate([row], self.baseline, self.attestations, self.source, "abc123", self.architecture)
        self.assertEqual(result["status"], "PASS", result["blockers"])
        self.assertEqual(result["ai_reviewed_files"], 1)
        self.assertEqual(result["human_reviewed_files"], 0)
        self.assertEqual(result["file_dispositions_complete"], 1)

    def test_incomplete_architecture_map_blocks(self):
        architecture = dict(self.architecture, stage_complete=False, pending_files=1)
        result = evaluate([self.row], self.baseline, self.attestations, self.source, "abc123", architecture)
        self.assertEqual(result["status"], "BLOCKED")
        self.assertTrue(any("Architecture evidence mapping is incomplete" in item for item in result["blockers"]))

    def test_missing_disposition_blocks(self):
        row = dict(self.row, audit_disposition="")
        result = evaluate([row], self.baseline, self.attestations, self.source, "abc123")
        self.assertEqual(result["status"], "BLOCKED")
        self.assertTrue(any("disposition" in item for item in result["blockers"]))

    def test_changed_live_hash_blocks(self):
        (self.source / "a.txt").write_text("changed", encoding="utf-8")
        result = evaluate([self.row], self.baseline, self.attestations, self.source, "abc123")
        self.assertEqual(result["status"], "BLOCKED")
        self.assertTrue(any("Live source hash" in item for item in result["blockers"]))

    def test_unapproved_baseline_blocks(self):
        baseline = dict(self.baseline, baseline_status="CANDIDATE_REQUIRES_REVIEW_APPROVAL")
        result = evaluate([self.row], baseline, self.attestations, self.source, "abc123")
        self.assertEqual(result["status"], "BLOCKED")
        self.assertTrue(any("not been explicitly approved" in item for item in result["blockers"]))

    def test_missing_area_signoff_blocks(self):
        attestations = {"required_areas": sorted(REQUIRED_AREAS), "attestations": {}}
        result = evaluate([self.row], self.baseline, attestations, self.source, "abc123")
        self.assertEqual(result["status"], "BLOCKED")
        self.assertTrue(any("review-area sign-off" in item for item in result["blockers"]))


if __name__ == "__main__":
    unittest.main()
