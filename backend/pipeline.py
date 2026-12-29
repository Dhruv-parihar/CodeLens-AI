from backend.analyser import analyse_codebase
from backend.graph_engine import generate_graph_report


def analyse_project(path, semantic_index=False):

    report = analyse_codebase(path)

    if report is None:
        return None

    report["graphs"] = generate_graph_report(report)

    if semantic_index:

        from backend.indexer import index_repository

        report["semantic_index"] = index_repository(
            path, report=report
        )

    return report
