import networkx as nx

from backend.graph_builder import resolve_python_import


def build_call_graph(report):

    graph = nx.DiGraph()
    symbols = report["intelligence"]["symbols"]

    index = {}
    files = {file["path"] for file in symbols}
    unresolved = []

    # Register all function definitions
    for file in symbols:

        path = file["path"]

        for function in file["functions"]:

            name = function["qualified_name"]
            line = function["start_line"]
            node_id = f"{path}::{name}@{line}"

            graph.add_node(
                node_id,
                name=function["name"],
                qualified_name=name,
                file=path,
                language=file["language"],
                line=line
            )

            index.setdefault((path, name), []).append(node_id)

    # Resolve function calls
    for file in symbols:

        path = file["path"]
        imported = {}

        if file["language"] == "Python":

            for item in file["imports"]:

                name = item.get("name")

                if not name or name == "*":
                    continue

                target_file = resolve_python_import(
                    item.get("module"),
                    files,
                    path,
                    name
                )

                if target_file:
                    alias = item.get("alias") or name

                    imported[alias] = (
                        target_file, name
                    )

        for call in file["calls"]:

            caller = call["caller"]
            callee = call["callee"]

            sources = index.get((path, caller), [])
            targets = []

            scope = caller.rpartition(".")[0]

            if callee.startswith(("self.", "this.")):
                method = callee.split(".", 1)[1]

                targets = index.get(
                    (path, f"{scope}.{method}"), []
                )

            elif "." not in callee:

                if scope:
                    targets = index.get(
                        (path, f"{scope}.{callee}"), []
                    )

                if not targets:
                    targets = index.get(
                        (path, callee), []
                    )

                if not targets and callee in imported:
                    targets = index.get(
                        imported[callee], []
                    )

            if len(sources) == 1 and len(targets) == 1:

                source = sources[0]
                target = targets[0]

                if graph.has_edge(source, target):
                    graph[source][target]["lines"].append(
                        call["line"]
                    )
                else:
                    graph.add_edge(
                        source,
                        target,
                        relationship="calls",
                        lines=[call["line"]]
                    )

            else:
                unresolved.append({
                    "file": path,
                    "caller": caller,
                    "callee": callee,
                    "line": call["line"]
                })

    return graph, unresolved
