import unittest
import tempfile
import networkx as nx

from pathlib import Path

from backend.analyser import analyse_codebase
from backend.graph_builder import (
    resolve_python_import,
    build_dependency_graph,
    detect_cycles,
    analyse_impact
)
from backend.call_graph import build_call_graph
from backend.inheritance_graph import build_inheritance_graph
from backend.pipeline import analyse_project


class TestGraphs(unittest.TestCase):

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)

    def tearDown(self):
        self.temp.cleanup()

    def write(self, name, source):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(source, encoding="utf-8")

    def test_absolute_import(self):
        files = {"backend/scanner.py"}

        self.assertEqual(
            resolve_python_import("backend.scanner", files),
            "backend/scanner.py"
        )

    def test_relative_import(self):
        files = {"backend/scanner.py"}

        self.assertEqual(
            resolve_python_import(
                ".scanner", files, "backend/main.py"
            ),
            "backend/scanner.py"
        )

    def test_submodule_import(self):
        files = {"backend/scanner.py"}

        self.assertEqual(
            resolve_python_import(
                ".", files, "backend/main.py", "scanner"
            ),
            "backend/scanner.py"
        )

    def test_standard_library(self):
        self.write("main.py", "import os")

        report = analyse_codebase(self.root)
        graph, unresolved = build_dependency_graph(report)

        self.assertEqual(
            unresolved[0]["category"],
            "standard_library"
        )

    def test_cycle_detection(self):
        graph = nx.DiGraph()
        graph.add_edges_from([
            ("A", "B"),
            ("B", "C"),
            ("C", "A")
        ])

        cycles = detect_cycles(graph)

        self.assertEqual(len(cycles), 1)
        self.assertEqual(set(cycles[0]), {"A", "B", "C"})

    def test_acyclic_graph(self):
        graph = nx.DiGraph()
        graph.add_edges_from([
            ("A", "B"),
            ("B", "C")
        ])

        self.assertEqual(detect_cycles(graph), [])

    def test_change_impact(self):
        graph = nx.DiGraph()
        graph.add_edges_from([
            ("A", "B"),
            ("B", "C")
        ])

        result = analyse_impact(graph, "C")

        self.assertEqual(
            result["potentially_affected"],
            ["A", "B"]
        )

    def test_function_call(self):
        self.write(
            "main.py",
            "def first():\n"
            "    second()\n"
            "def second(): pass\n"
        )

        graph, unresolved = build_call_graph(
            analyse_codebase(self.root)
        )

        self.assertEqual(graph.number_of_nodes(), 2)
        self.assertEqual(graph.number_of_edges(), 1)

    def test_cross_file_call(self):
        self.write("helper.py", "def greet(): pass")

        self.write(
            "main.py",
            "from helper import greet\n"
            "def run(): greet()\n"
        )

        graph, unresolved = build_call_graph(
            analyse_codebase(self.root)
        )

        self.assertTrue(
            graph.has_edge(
                "main.py::run@2",
                "helper.py::greet@1"
            )
        )

    def test_repeated_calls(self):
        self.write(
            "main.py",
            "def first():\n"
            "    second()\n"
            "    second()\n"
            "def second(): pass\n"
        )

        graph, unresolved = build_call_graph(
            analyse_codebase(self.root)
        )

        self.assertEqual(graph.number_of_edges(), 1)

        edge = list(graph.edges(data=True))[0]

        self.assertEqual(edge[2]["lines"], [2, 3])

    def test_inheritance(self):
        self.write(
            "animals.py",
            "class Animal: pass\n"
            "class Dog(Animal): pass\n"
        )

        graph = build_inheritance_graph(
            analyse_codebase(self.root)
        )

        self.assertEqual(graph.number_of_nodes(), 2)

        self.assertTrue(
            graph.has_edge(
                "animals.py::Dog@2",
                "animals.py::Animal@1"
            )
        )

    def test_java_dependency(self):
        self.write(
            "Player.java",
            "package game; class Player {}"
        )

        self.write(
            "Main.java",
            "package game;\n"
            "import game.Player;\n"
            "class Main {}"
        )

        graph, unresolved = build_dependency_graph(
            analyse_codebase(self.root)
        )

        self.assertTrue(
            graph.has_edge("Main.java", "Player.java")
        )

    def test_complete_pipeline(self):
        self.write("main.py", "def main(): pass")

        report = analyse_project(self.root)

        self.assertIn("intelligence", report)
        self.assertIn("graphs", report)

        summary = report["graphs"]["summary"]

        self.assertEqual(summary["file_nodes"], 1)
        self.assertEqual(summary["function_nodes"], 1)


if __name__ == "__main__":
    unittest.main()
