import unittest
import tempfile
from pathlib import Path

from backend.java_parser import parse_java_file


class TestJavaParser(unittest.TestCase):

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.path = Path(self.temp.name) / "Player.java"

    def tearDown(self):
        self.temp.cleanup()

    def parse(self, source):
        self.path.write_text(source, encoding="utf-8")
        return parse_java_file(self.path)

    def test_class(self):
        r = self.parse("class Player {}")
        self.assertEqual(r["classes"][0]["name"], "Player")

    def test_method(self):
        r = self.parse("class Player { void move() {} }")
        self.assertEqual(
            r["functions"][0]["qualified_name"],
            "Player.move"
        )

    def test_constructor(self):
        r = self.parse("class Player { Player() {} }")
        self.assertEqual(
            r["functions"][0]["kind"],
            "constructor_declaration"
        )

    def test_import(self):
        r = self.parse("import java.util.List; class Player {}")
        self.assertEqual(len(r["imports"]), 1)

    def test_method_call(self):
        r = self.parse(
            'class Player { void move() { System.out.println("Hi"); } }'
        )
        self.assertEqual(
            r["calls"][0]["callee"],
            "System.out.println"
        )

    def test_syntax_error(self):
        r = self.parse("class Player {")
        self.assertTrue(r["errors"])

    def test_missing_file(self):
        r = parse_java_file(self.path)
        self.assertTrue(r["errors"])


if __name__ == "__main__":
    unittest.main()
