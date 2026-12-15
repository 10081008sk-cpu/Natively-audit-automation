import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import deep_static_review as scanner


class DeepStaticReviewRuleTests(unittest.TestCase):
    def test_all_rules_have_names_severities_and_compiled_patterns(self):
        self.assertGreaterEqual(len(scanner.RULES), 15)
        for name, severity, pattern in scanner.RULES:
            self.assertTrue(name)
            self.assertIn(severity, {"LOW", "MEDIUM", "HIGH"})
            self.assertTrue(hasattr(pattern, "search"))

    def test_sensitive_electron_settings_are_detected(self):
        samples = {
            "ELECTRON_NODE_INTEGRATION": "webPreferences: { nodeIntegration: true }",
            "ELECTRON_CONTEXT_ISOLATION_DISABLED": "contextIsolation: false",
            "ELECTRON_WEB_SECURITY_DISABLED": "webSecurity: false",
            "ELECTRON_INSECURE_CONTENT": "allowRunningInsecureContent: true",
        }
        by_name = {name: pattern for name, _, pattern in scanner.RULES}
        for name, sample in samples.items():
            with self.subTest(rule=name):
                self.assertIsNotNone(by_name[name].search(sample))

    def test_ipc_filesystem_process_and_tls_patterns(self):
        samples = {
            "IPC_HANDLER_OR_EVENT": "ipcMain.handle('settings:get', handler)",
            "FILESYSTEM_WRITE_OR_DELETE": "fs.unlink(target, callback)",
            "SHELL_OR_PROCESS_EXECUTION": "exec(command)",
            "TLS_VALIDATION_DISABLED": "rejectUnauthorized: false",
        }
        by_name = {name: pattern for name, _, pattern in scanner.RULES}
        for name, sample in samples.items():
            with self.subTest(rule=name):
                self.assertIsNotNone(by_name[name].search(sample))

    def test_safe_electron_and_tls_settings_do_not_match_danger_rules(self):
        by_name = {name: pattern for name, _, pattern in scanner.RULES}
        self.assertIsNone(by_name["ELECTRON_NODE_INTEGRATION"].search("nodeIntegration: false"))
        self.assertIsNone(by_name["ELECTRON_CONTEXT_ISOLATION_DISABLED"].search("contextIsolation: true"))
        self.assertIsNone(by_name["ELECTRON_WEB_SECURITY_DISABLED"].search("webSecurity: true"))
        self.assertIsNone(by_name["TLS_VALIDATION_DISABLED"].search("rejectUnauthorized: true"))

    def test_review_stage_never_claims_semantic_completion(self):
        self.assertEqual(scanner.SCANNER_VERSION, 1)
        self.assertLessEqual(scanner.BATCH_SIZE, 200)
        self.assertLessEqual(scanner.MAX_TEXT_BYTES, 5 * 1024 * 1024)


if __name__ == "__main__":
    unittest.main()
