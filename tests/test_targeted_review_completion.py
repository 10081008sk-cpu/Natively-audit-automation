import unittest
from scripts.targeted_review_completion import priority, validate_segment
from scripts.reconcile_file_completion import ranges_cover_file

class TargetedCompletionTests(unittest.TestCase):
    def test_critical_priority_order(self):
        self.assertLess(priority("electron/main.ts"), priority("src/audio/stt.ts"))
        self.assertLess(priority("src/audio/stt.ts"), priority("src/components/Button.tsx"))

    def test_requires_dependencies_and_callers(self):
        part = {"review_status":"COMPLETE","summary":"reviewed","responsibilities":[],"execution_flows":[],
                "dependencies_and_callers":{"dependencies":[],"callers":[]},"findings":[],
                "positive_controls":[],"unresolved_questions":[],"validation_not_run":[],\n                "change_guidance":{"safe_extension_points":[],"invariants":[],"removal_checks":[],"tests_to_update":[],"side_effects":[]}}
        self.assertEqual(validate_segment(part,"x.ts",1,10)["source_lines"],"1-10")
        del part["dependencies_and_callers"]
        with self.assertRaises(ValueError): validate_segment(part,"x.ts",1,10)

    def test_segment_coverage_is_contiguous(self):
        self.assertTrue(ranges_cover_file({"reviewed_line_ranges":[{"source_lines":"1-10"},{"source_lines":"11-20"}]},20))
        self.assertFalse(ranges_cover_file({"reviewed_line_ranges":[{"source_lines":"1-10"},{"source_lines":"12-20"}]},20))

if __name__ == "__main__":
    unittest.main()
