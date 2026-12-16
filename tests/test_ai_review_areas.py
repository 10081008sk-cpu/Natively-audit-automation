import json
import tempfile
import unittest
from pathlib import Path

from scripts.ai_review_areas import compact_review


class AreaReviewTests(unittest.TestCase):
    def test_compacts_structured_dependencies_and_callers(self):
        payload = {
            "summary": "A focused file review.",
            "responsibilities": ["handles requests"],
            "execution_flows": [{"name": "request"}],
            "dependencies_and_callers": {
                "dependencies": ["electron", "fs"],
                "callers": ["main.ts"],
            },
            "findings": [],
            "unresolved_questions": [],
            "validation_not_run": ["runtime test"],
            "limitations": ["static only"],
        }
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "review.md"
            path.write_text("# Review\n\n## Structured review\n\n" + json.dumps(payload), encoding="utf-8")
            result = compact_review(path, "AUDIT/FILE_REVIEWS/review.md")
        self.assertEqual(result["dependencies_and_callers"]["dependencies"], ["electron", "fs"])
        self.assertEqual(result["dependencies_and_callers"]["callers"], ["main.ts"])
        self.assertEqual(result["summary"], "A focused file review.")


if __name__ == "__main__":
    unittest.main()
