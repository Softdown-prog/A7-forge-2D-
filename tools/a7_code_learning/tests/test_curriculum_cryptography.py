"""Offline checks against fixed external known-answer vectors."""
import hashlib
import hmac
import unittest

from tools.a7_code_learning.curriculum_cryptography import (
    DIALOGUES, LESSONS, RFC4231_CASE1, SHA256_CASES, SUBJECT,
)


class CryptographyCurriculumTests(unittest.TestCase):
    def test_sha256_known_answers_and_exact_bytes(self):
        for value, expected in SHA256_CASES:
            with self.subTest(value=value):
                self.assertEqual(hashlib.sha256(value).hexdigest(), expected)
                self.assertNotEqual(hashlib.sha256(value + b"\n").hexdigest(), expected)
                digest = hashlib.sha256()
                for byte in value:
                    digest.update(bytes([byte]))
                self.assertEqual(digest.hexdigest(), expected)
        self.assertIn(SHA256_CASES[1][1], next(row[-1] for row in LESSONS if row[0] == "crypto-sha256-bytes"))

    def test_hmac_known_answer_and_binary_verification(self):
        key, message, expected = RFC4231_CASE1
        tag = hmac.digest(key, message, "sha256")
        self.assertTrue(hmac.compare_digest(tag, bytes.fromhex(expected)))
        self.assertFalse(hmac.compare_digest(hmac.digest(key, message + b"!", "sha256"), tag))
        self.assertFalse(hmac.compare_digest(hmac.digest(b"\x00" + key[1:], message, "sha256"), tag))
        self.assertIn(expected, next(row[-1] for row in LESSONS if row[0] == "crypto-hmac-rfc"))

    def test_curriculum_family_ownership_and_nonempty_fields(self):
        entries = [*LESSONS, *DIALOGUES]
        self.assertEqual(len({row[0] for row in entries}), len(entries))
        for split in ("train", "validation", "test"):
            self.assertGreaterEqual(sum(row[1] == split for row in LESSONS), 3)
            self.assertGreaterEqual(sum(row[1] == split for row in DIALOGUES), 1)
        self.assertEqual({row[2] for row in entries}, {SUBJECT})
        questions = [row[3] for row in LESSONS] + [q for row in DIALOGUES for q, _ in row[3]]
        self.assertEqual(len(questions), len(set(questions)))
        for row in LESSONS:
            self.assertTrue(row[3].endswith("?") and row[4].strip())
        for row in DIALOGUES:
            self.assertGreaterEqual(len(row[3]), 2)
            self.assertTrue(all(q.endswith("?") and a.strip() for q, a in row[3]))


if __name__ == "__main__":
    unittest.main()
