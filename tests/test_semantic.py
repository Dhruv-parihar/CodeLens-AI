import unittest
import tempfile

from pathlib import Path
from unittest.mock import patch

from backend.chunker import (
    chunk_repository,
    split_region
)

from backend.evaluator import calculate_metrics
from backend.search_engine import SemanticSearchEngine


class TestSemantic(unittest.TestCase):

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)

    def tearDown(self):
        self.temp.cleanup()

    def test_function_chunk(self):

        (self.root / "main.py").write_text(
            "def hello():\n    return 1\n",
            encoding="utf-8"
        )

        chunks = chunk_repository(self.root)

        self.assertEqual(len(chunks), 1)
        self.assertEqual(chunks[0]["symbol"], "hello")

    def test_deterministic_ids(self):

        (self.root / "main.py").write_text(
            "def hello(): pass",
            encoding="utf-8"
        )

        first = chunk_repository(self.root)
        second = chunk_repository(self.root)

        self.assertEqual(first, second)

    def test_chunk_overlap(self):

        lines = ["example"] * 100

        chunks = split_region(
            "main.py", "Python", "test",
            "function", 1, 100,
            lines, 40, 10
        )

        self.assertEqual(chunks[0]["end_line"], 40)
        self.assertEqual(chunks[1]["start_line"], 31)

    def test_invalid_overlap(self):

        with self.assertRaises(ValueError):
            chunk_repository(
                self.root,
                max_lines=10,
                overlap=10
            )

    def test_empty_repository(self):

        self.assertEqual(
            chunk_repository(self.root), []
        )

    def test_metrics(self):

        results = [
            {"symbol": "wrong"},
            {"symbol": "correct"}
        ]

        metrics = calculate_metrics(
            results, ["correct"], 2
        )

        self.assertEqual(metrics["precision"], 0.5)
        self.assertEqual(metrics["recall"], 1.0)
        self.assertEqual(metrics["reciprocal_rank"], 0.5)

    def test_missing_relevant_result(self):

        metrics = calculate_metrics(
            [{"symbol": "wrong"}],
            ["correct"], 1
        )

        self.assertEqual(metrics["hit"], 0)
        self.assertEqual(metrics["reciprocal_rank"], 0)

    def test_duplicate_symbols(self):

        metrics = calculate_metrics(
            [
                {"symbol": "correct"},
                {"symbol": "correct"}
            ],
            ["correct"], 2
        )

        self.assertEqual(metrics["recall"], 1.0)
        self.assertEqual(metrics["precision"], 0.5)

    def test_empty_search(self):

        engine = SemanticSearchEngine()

        self.assertEqual(engine.search("hello"), [])

    def test_vector_ranking(self):

        import numpy as np

        engine = SemanticSearchEngine()

        engine.chunks = [
            {
                "id": "a",
                "path": "a.py",
                "language": "Python",
                "symbol": "first",
                "start_line": 1,
                "end_line": 1,
                "content": "first"
            },
            {
                "id": "b",
                "path": "b.py",
                "language": "Python",
                "symbol": "second",
                "start_line": 1,
                "end_line": 1,
                "content": "second"
            }
        ]

        engine.matrix = np.array(
            [[1, 0], [0, 1]],
            dtype=np.float32
        )

        with patch(
            "backend.search_engine.embed_query",
            return_value=[1, 0]
        ):
            results = engine.search("query", top_k=1)

        self.assertEqual(results[0]["symbol"], "first")


if __name__ == "__main__":
    unittest.main()
