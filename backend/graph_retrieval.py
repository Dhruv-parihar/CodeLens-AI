from collections import deque

from backend.analyser import analyse_codebase
from backend.call_graph import build_call_graph
from backend.chunker import chunk_repository


class GraphRetriever:

    def __init__(self, path):

        self.report = analyse_codebase(path)

        if self.report is None:
            raise ValueError("Invalid repository path")

        self.graph, self.unresolved = build_call_graph(
            self.report
        )

        self.chunks = chunk_repository(
            path, report=self.report
        )

        self.chunk_index = {}

        for chunk in self.chunks:

            key = (chunk["path"], chunk["symbol"])

            self.chunk_index.setdefault(
                key, []
            ).append(chunk)

    def find_nodes(self, chunk):

        matches = []

        for node, data in self.graph.nodes(data=True):

            if (
                data["file"] == chunk["path"]
                and data["qualified_name"] == chunk["symbol"]
                and data["line"] <= chunk["start_line"]
            ):
                matches.append(node)

        if len(matches) == 1:
            return matches

        return []

    def expand(self, results, depth=1, max_extra=5):

        if depth < 0 or max_extra < 0:
            raise ValueError("Invalid expansion settings")

        expanded = [
            {**result, "retrieval_type": "hybrid"}
            for result in results
        ]

        if depth == 0 or max_extra == 0:
            return expanded

        seen_chunks = {r["id"] for r in results}
        visited = set()
        queue = deque()

        for result in results:

            for node in self.find_nodes(result):

                if node not in visited:
                    visited.add(node)
                    queue.append((node, 0))

        added = 0

        while queue and added < max_extra:

            node, distance = queue.popleft()

            if distance >= depth:
                continue

            neighbours = sorted(
                set(self.graph.successors(node))
                | set(self.graph.predecessors(node))
            )

            for neighbour in neighbours:

                if neighbour in visited:
                    continue

                visited.add(neighbour)

                queue.append(
                    (neighbour, distance + 1)
                )

                data = self.graph.nodes[neighbour]

                key = (
                    data["file"],
                    data["qualified_name"]
                )

                for chunk in self.chunk_index.get(key, []):

                    if chunk["id"] in seen_chunks:
                        continue

                    if added >= max_extra:
                        break

                    expanded.append({
                        **chunk,
                        "score": None,
                        "retrieval_type": "graph",
                        "graph_distance": distance + 1,
                        "related_to": node
                    })

                    seen_chunks.add(chunk["id"])
                    added += 1

        return expanded
