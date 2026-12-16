import unittest
from scripts.build_review_queue import build_rows, classify

class ReviewQueueTests(unittest.TestCase):
    def test_priority_routing(self):
        self.assertEqual(classify("electron/preload.ts")[0], "P0")
        self.assertEqual(classify("services/SherpaSTT.ts")[0], "P1")
        self.assertEqual(classify("services/LicenseManager.ts")[0], "P2")
        self.assertEqual(classify("renderer/components/Button.tsx")[0], "P3")

    def test_done_requires_matching_commit_hash_and_evidence(self):
        base = {
            "path": "electron/main.ts",
            "status": "STATIC_REVIEWED",
            "source_commit": "abc",
            "sha256": "123",
            "audit_source_commit": "abc",
            "audit_sha256": "123",
            "audit_disposition": "AI_REVIEWED",
            "audit_evidence": "AUDIT/FILE_REVIEWS/electron_main_ts.md",
        }
        self.assertEqual(build_rows([base])[0]["priority"], "DONE")
        stale = dict(base, audit_sha256="old")
        self.assertEqual(build_rows([stale])[0]["priority"], "P0")
        no_evidence = dict(base, audit_evidence="")
        self.assertEqual(build_rows([no_evidence])[0]["priority"], "P0")

    def test_blocked_binary_or_non_utf8_files_are_not_semantic_queue_items(self):
        row = {
            "path": "assets/model.onnx",
            "status": "BLOCKED_NON_UTF8",
            "source_commit": "abc",
            "sha256": "123",
        }
        result = build_rows([row])[0]
        self.assertEqual(result["priority"], "FORMAT")
        self.assertEqual(result["review_status"], "FORMAT_REVIEW_REQUIRED")

    def test_pending_static_text_remains_semantic_queue_item(self):
        row = {
            "path": "electron/service.ts",
            "status": "STATIC_REVIEWED",
            "source_commit": "abc",
            "sha256": "123",
        }
        result = build_rows([row])[0]
        self.assertEqual(result["priority"], "P0")
        self.assertEqual(result["review_status"], "PENDING")

if __name__ == "__main__":
    unittest.main()
