import json
import networkx as nx

from backend.analyser import analyse_codebase


def resolve_python_import(module, files):

    if not module or module.startswith("."):
        return None

    module_path = module.replace(".", "/")

    candidates = [
        module_path + ".py",
        module_path + "/__init__.py"
    ]

    for candidate in candidates:
        if candidate in files:
            return candidate

    return None


def build_dependency_graph(report):

    graph = nx.DiGraph()

    symbols = report["intelligence"]["symbols"]

    files = {
        file["path"] for file in symbols
    }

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

            target = resolve_python_import(
                module, files
            )

            if target is not None:

                graph.add_edge(
                    source,
                    target,
                    relationship="imports"
                )

            else:

                unresolved_imports.append({
                    "file": source,
                    "module": module
                })

    return graph, unresolved_imports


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

        print(json.dumps(result, indent=4))
