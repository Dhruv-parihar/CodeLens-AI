import unittest
import tempfile
from pathlib import Path

from backend.code_parser import parse_file
from backend.analyser import analyse_codebase


class TestAnalyser(unittest.TestCase):

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.path = Path(self.temp.name)

    def tearDown(self):
        self.temp.cleanup()

    def test_python_dispatch(self):
        file = self.path / "main.py"
        file.write_text("def main(): pass", encoding="utf-8")
        self.assertEqual(parse_file(file)["language"], "Python")

    def test_java_dispatch(self):
        file = self.path / "Main.java"
        file.write_text("class Main {}", encoding="utf-8")
        self.assertEqual(parse_file(file)["language"], "Java")

    def test_unsupported_language(self):
        r = parse_file(self.path / "main.cpp")
        self.assertTrue(r["errors"])

    def test_repository_analysis(self):
        (self.path / "main.py").write_text(
            "def main(): pass", encoding="utf-8"
        )

        (self.path / "Main.java").write_text(
            "class Main { void run() {} }", encoding="utf-8"
        )

        (self.path / "README.md").write_text(
            "# Test Project", encoding="utf-8"
        )

        r = analyse_codebase(self.path)
        i = r["intelligence"]

        self.assertEqual(r["total_files"], 3)
        self.assertEqual(i["parsed_files"], 2)
        self.assertEqual(i["skipped_files"], 1)
        self.assertEqual(i["total_functions"], 2)
        self.assertEqual(i["total_classes"], 1)
        self.assertEqual(i["errors"], [])


if __name__ == "__main__":
    unittest.main()
