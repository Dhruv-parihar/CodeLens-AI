from backend.graph_builder import (
    build_dependency_graph,
    detect_cycles,
    analyse_impact,
    graph_to_dict
)

from backend.call_graph import build_call_graph
from backend.inheritance_graph import build_inheritance_graph


def build_all_graphs(report):

    dependency_graph, unresolved_imports = (
        build_dependency_graph(report)
    )

    call_graph, unresolved_calls = (
        build_call_graph(report)
    )

    inheritance_graph = build_inheritance_graph(report)

    return {
        "dependencies": dependency_graph,
        "calls": call_graph,
        "inheritance": inheritance_graph,
        "unresolved_imports": unresolved_imports,
        "unresolved_calls": unresolved_calls
    }


def generate_graph_report(report):

    graphs = build_all_graphs(report)

    dependencies = graphs["dependencies"]
    calls = graphs["calls"]
    inheritance = graphs["inheritance"]

    return {
        "summary": {
            "file_nodes": dependencies.number_of_nodes(),
            "file_edges": dependencies.number_of_edges(),
            "function_nodes": calls.number_of_nodes(),
            "function_edges": calls.number_of_edges(),
            "class_nodes": inheritance.number_of_nodes(),
            "inheritance_edges": inheritance.number_of_edges()
        },

        "dependency_graph": graph_to_dict(dependencies),
        "call_graph": graph_to_dict(calls),
        "inheritance_graph": graph_to_dict(inheritance),

        "circular_dependencies": detect_cycles(dependencies),

        "unresolved_imports": graphs["unresolved_imports"],
        "unresolved_calls": graphs["unresolved_calls"]
    }


def get_change_impact(report, file_path):

    graph, _ = build_dependency_graph(report)

    return analyse_impact(graph, file_path)
