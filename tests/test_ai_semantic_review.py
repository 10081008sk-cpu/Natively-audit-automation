import unittest
from scripts.ai_semantic_review import secret_scan, split_review_chunks

class SecretScreenTests(unittest.TestCase):
    def test_blocks_private_key(self):
        self.assertTrue(secret_scan("x.py", b"-----BEGIN PRIVATE KEY-----\\nabc"))

    def test_blocks_github_token(self):
        self.assertTrue(secret_scan("x.py", b"ghp_ABCDEFGHIJKLMNOPQRSTUVWXYZ123456"))

    def test_large_text_is_split_without_losing_lines(self):
        source = "".join(f"line-{i}\\n" for i in range(1, 21))
        chunks = split_review_chunks(source, max_chars=30)
        self.assertEqual(chunks[0][0], 1)
        self.assertEqual(chunks[-1][1], 20)
        self.assertEqual("".join(chunk[2] for chunk in chunks), source)
        self.assertEqual(chunks[1][0], chunks[0][1] + 1)

    def test_rejects_single_oversized_line(self):
        with self.assertRaises(ValueError):
            split_review_chunks("x" * 31, max_chars=30)

    def test_allows_placeholder(self):
        self.assertEqual(secret_scan("x.py", b'api_key = "YOUR_API_KEY_HERE"'), [])

if __name__ == "__main__":
    unittest.main()
