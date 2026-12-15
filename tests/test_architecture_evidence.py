import unittest

from scripts.architecture_evidence import parse_file, resolve_relative_import


class ArchitectureEvidenceTests(unittest.TestCase):
    def test_relative_typescript_import_resolution(self):
        known = {"src/main.ts", "src/preload.ts"}
        self.assertEqual(
            resolve_relative_import("src/main.ts", "./preload", known),
            "src/preload.ts",
        )

    def test_parser_collects_symbols_and_ipc_channel(self):
        source = (
            'import { ipcRenderer } from "electron";\n'
            'export function startSession() {}\n'
            'ipcRenderer.invoke("session:start");\n'
        ).encode("utf-8")
        record = parse_file("src/renderer.ts", source, "test-hash")
        self.assertEqual(record["status"], "MAPPED")
        self.assertIn(
            {"name": "startSession", "kind": "function", "line": 2},
            record["symbols"],
        )
        self.assertIn(
            {"api": "ipcRenderer.invoke", "channel": "session:start", "line": 3},
            record["ipc_references"],
        )
        self.assertIn("electron", [item["specifier"] for item in record["imports"]])

    def test_oversized_file_is_not_parsed(self):
        record = parse_file("large.ts", b"x" * (5 * 1024 * 1024 + 1), "test-hash")
        self.assertEqual(record["status"], "MAPPING_BLOCKED_OVERSIZE")


if __name__ == "__main__":
    unittest.main()
