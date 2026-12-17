import unittest
from scripts.build_file_review_queues import classify

class FileReviewQueueTests(unittest.TestCase):
    def test_source_and_document_queues(self):
        self.assertEqual(classify("electron/main.ts"), ("source_code", "source"))
        self.assertEqual(classify("docs/audit.pdf"), ("documents", "document"))

    def test_config_dependency_and_binary_queues(self):
        self.assertEqual(classify("package-lock.json"), ("dependency_manifest", "dependency"))
        self.assertEqual(classify("config/settings.yaml"), ("configuration", "configuration"))
        self.assertEqual(classify("assets/model.onnx"), ("model_artifact", "binary"))
        self.assertEqual(classify("assets/icon.png"), ("visual_asset", "asset"))

    def test_unknown_files_are_not_silently_excluded(self):
        self.assertEqual(classify("misc/unknown.blob"), ("unclassified", "unknown"))

if __name__ == "__main__":
    unittest.main()
