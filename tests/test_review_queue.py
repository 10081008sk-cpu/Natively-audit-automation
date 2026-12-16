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

if __name__ == "__main__":
    unittest.main()
