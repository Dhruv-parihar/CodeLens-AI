import unittest
import tempfile
from pathlib import Path

from backend.parser import parse_python_file


class TestPythonParser(unittest.TestCase):

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.path = Path(self.temp.name) / "sample.py"

    def tearDown(self):
        self.temp.cleanup()

    def parse(self, source):
        self.path.write_text(source, encoding="utf-8")
        return parse_python_file(self.path)

    def test_function(self):
        r = self.parse("def add(a, b): return a+b")
        self.assertEqual(r["functions"][0]["name"], "add")

    def test_parameters(self):
        r = self.parse("def add(a: int, b: int): pass")
        params = r["functions"][0]["parameters"]
        self.assertEqual(len(params), 2)
        self.assertEqual(params[0]["type"], "int")

    def test_class(self):
        r = self.parse("class Player: pass")
        self.assertEqual(r["classes"][0]["name"], "Player")

    def test_method_scope(self):
        r = self.parse("class Player:\n    def move(self): pass")
        self.assertEqual(
            r["functions"][0]["qualified_name"],
            "Player.move"
        )

    def test_import(self):
        r = self.parse("import os")
        self.assertEqual(r["imports"][0]["module"], "os")

    def test_function_call(self):
        r = self.parse("def hello(): print('Hello')")
        self.assertEqual(r["calls"][0]["callee"], "print")
        self.assertEqual(r["calls"][0]["caller"], "hello")

    def test_async_function(self):
        r = self.parse("async def fetch(): pass")
        self.assertTrue(r["functions"][0]["async"])

    def test_syntax_error(self):
        r = self.parse("def broken(")
        self.assertTrue(r["errors"])

    def test_missing_file(self):
        r = parse_python_file(self.path)
        self.assertTrue(r["errors"])


if __name__ == "__main__":
    unittest.main()
