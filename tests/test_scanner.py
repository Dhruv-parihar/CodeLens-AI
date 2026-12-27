import unittest
import tempfile
from pathlib import Path

from backend.scanner import scan_repository


class TestScanner(unittest.TestCase):

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.path = Path(self.temp.name)

    def tearDown(self):
        self.temp.cleanup()

    def test_language_detection(self):
        (self.path / "Main.java").write_text(
            "class Main {}", encoding="utf-8"
        )

        report = scan_repository(self.path)

        self.assertEqual(report["languages"], {"Java": 1})

    def test_line_count(self):
        (self.path / "main.py").write_text(
            "a = 1\nb = 2\nprint(a+b)\n",
            encoding="utf-8"
        )

        report = scan_repository(self.path)

        self.assertEqual(report["total_lines"], 3)

    def test_ignored_directories(self):
        for name in [".git", "venv"]:
            folder = self.path / name
            folder.mkdir()
            (folder / "hidden.py").write_text(
                "print('hidden')", encoding="utf-8"
            )

        report = scan_repository(self.path)

        self.assertEqual(report["total_files"], 0)

    def test_unsupported_files(self):
        (self.path / "image.png").write_bytes(b"test")

        report = scan_repository(self.path)

        self.assertEqual(report["total_files"], 0)

    def test_invalid_path(self):
        self.assertIsNone(
            scan_repository(self.path / "missing")
        )

    def test_empty_repository(self):
        report = scan_repository(self.path)

        self.assertEqual(report["total_files"], 0)
        self.assertEqual(report["total_lines"], 0)


if __name__ == "__main__":
    unittest.main()
