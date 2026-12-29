import json
import sys
import networkx as nx

from pathlib import PurePosixPath
from itertools import islice
from backend.analyser import analyse_codebase
from backend.java_dependencies import add_java_dependencies


def resolve_python_import(module, files, source="", name=None):

    if module is None:
        return None

    if module.startswith("."):

        level = len(module) - len(module.lstrip("."))
        remainder = module.lstrip(".")

        package = list(PurePosixPath(source).parent.parts)

        if level > len(package):
            return None

        if level > 1:
            package = package[:-(level - 1)]

        parts = package + remainder.split(".") if remainder else package

        module_path = "/".join(parts)

    else:
        module_path = module.replace(".", "/")

    candidates = []

    if name and name != "*":
        candidates.extend([
            f"{module_path}/{name}.py",
            f"{module_path}/{name}/__init__.py"
        ])

    candidates.extend([
        module_path + ".py",
        module_path + "/__init__.py"
    ])

    for candidate in candidates:
        if candidate in files:
            return candidate

    return None


def build_dependency_graph(report):

    graph = nx.DiGraph()

    symbols = report["intelligence"]["symbols"]
    files = {file["path"] for file in symbols}

    unresolved_imports = []

    for file in symbols:
        graph.add_node(
            file["path"],
            language=file["language"]
        )

    for file in symbols:

        if file["language"] != "Python":
            continue

        source = file["path"]

        for item in file["imports"]:

            module = item.get("module")
            name = item.get("name")

            target = resolve_python_import(
                module, files, source, name
            )

            if target is not None:

                graph.add_edge(
                    source,
                    target,
                    relationship="imports"
                )

            else:

                root_module = (module or "").split(".")[0]

                if root_module in sys.stdlib_module_names:
                    category = "standard_library"
                else:
                    category = "unresolved"

                unresolved_imports.append({
                    "file": source,
                    "module": module,
                    "category": category
                })

    add_java_dependencies(graph, symbols, unresolved_imports)

    return graph, unresolved_imports


def detect_cycles(graph, limit=100):
    return list(islice(nx.simple_cycles(graph), limit))


def analyse_impact(graph, node):

    if node not in graph:
        return {"error": "Node not found"}

    return {
        "node": node,
        "direct_dependencies":
            sorted(graph.successors(node)),
        "direct_dependents":
            sorted(graph.predecessors(node)),
        "transitive_dependencies":
            sorted(nx.descendants(graph, node)),
        "potentially_affected":
            sorted(nx.ancestors(graph, node))
    }


def graph_to_dict(graph):

    return {
        "total_nodes": graph.number_of_nodes(),
        "total_edges": graph.number_of_edges(),

        "nodes": [
            {"id": node, **data}
            for node, data in graph.nodes(data=True)
        ],

        "edges": [
            {
                "source": source,
                "target": target,
                **data
            }
            for source, target, data
            in graph.edges(data=True)
        ]
    }


if __name__ == "__main__":

    path = input("Enter repository path: ").strip()

    report = analyse_codebase(path)

    if report is not None:

        graph, unresolved = build_dependency_graph(report)

        result = graph_to_dict(graph)
        result["unresolved_imports"] = unresolved
        result["cycles"] = detect_cycles(graph)

        print(json.dumps(result, indent=4))
