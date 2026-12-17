import unittest
from scripts.reconcile_file_completion import ranges_cover_file

class FileCompletionLedgerTests(unittest.TestCase):
    def test_contiguous_single_range(self):
        self.assertTrue(ranges_cover_file({"reviewed_line_ranges":[{"source_lines":"1-20"}]},20))

    def test_contiguous_chunks(self):
        self.assertTrue(ranges_cover_file({"reviewed_line_ranges":[{"source_lines":"1-10"},{"source_lines":"11-25"}]},25))

    def test_gap_is_not_complete(self):
        self.assertFalse(ranges_cover_file({"reviewed_line_ranges":[{"source_lines":"1-10"},{"source_lines":"12-25"}]},25))

    def test_partial_range_is_not_complete(self):
        self.assertFalse(ranges_cover_file({"reviewed_line_ranges":[{"source_lines":"1-19"}]},20))

    def test_malformed_range_is_not_complete(self):
        self.assertFalse(ranges_cover_file({"reviewed_line_ranges":[{"source_lines":"lines 1 to 20"}]},20))

if __name__ == "__main__":
    unittest.main()
