import unittest

from scripts.reconcile_historical_reviews import parse_hash_rows


class HistoricalReviewTests(unittest.TestCase):
    def test_matches_exact_historical_sha_to_current_manifest(self):
        digest = "a" * 64
        content = "| File | SHA-256 |\n|---|---|\n| `electron/main.ts` | `" + digest + "` |\n"
        rows = parse_hash_rows(content, {"electron/main.ts": {"sha256": digest}})
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["status"], "HASH_MATCH_CURRENT_SOURCE")

    def test_marks_mismatched_sha_as_stale(self):
        old = "a" * 64
        current = "b" * 64
        content = "| `electron/main.ts` | `" + old + "` |\n"
        rows = parse_hash_rows(content, {"electron/main.ts": {"sha256": current}})
        self.assertEqual(rows[0]["status"], "HASH_MISMATCH_STALE_EVIDENCE")

    def test_does_not_promote_unknown_paths(self):
        digest = "c" * 64
        content = "| `old/path.ts` | `" + digest + "` |\n"
        rows = parse_hash_rows(content, {})
        self.assertEqual(rows[0]["status"], "NOT_IN_CURRENT_MANIFEST")


if __name__ == "__main__":
    unittest.main()
