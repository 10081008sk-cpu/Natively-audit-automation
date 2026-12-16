import unittest
from scripts.ai_semantic_review import secret_scan

class SecretScreenTests(unittest.TestCase):
    def test_blocks_private_key(self):
        self.assertTrue(secret_scan("x.py", b"-----BEGIN PRIVATE KEY-----\\nabc"))

    def test_blocks_github_token(self):
        self.assertTrue(secret_scan("x.py", b"ghp_ABCDEFGHIJKLMNOPQRSTUVWXYZ123456"))

    def test_allows_placeholder(self):
        self.assertEqual(secret_scan("x.py", b'api_key = "YOUR_API_KEY_HERE"'), [])

if __name__ == "__main__":
    unittest.main()
