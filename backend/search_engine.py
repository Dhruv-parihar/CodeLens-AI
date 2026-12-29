import numpy as np

from backend.chunker import chunk_repository
from backend.embeddings import embed_chunks, embed_query


class SemanticSearchEngine:

    def __init__(self):
        self.chunks = []
        self.matrix = None

    def index_repository(self, path):

        chunks = chunk_repository(path)
        self.chunks = embed_chunks(chunks)

        if not self.chunks:
            self.matrix = None
            return 0

        self.matrix = np.asarray(
            [c["embedding"] for c in self.chunks],
            dtype=np.float32
        )

        return len(self.chunks)

    def search(self, query, top_k=5):

        if self.matrix is None:
            return []

        if not query.strip() or top_k <= 0:
            return []

        query_vector = np.asarray(
            embed_query(query),
            dtype=np.float32
        )

        scores = self.matrix @ query_vector

        indices = np.argsort(scores)[::-1][:top_k]

        results = []

        for index in indices:

            chunk = self.chunks[index]

            results.append({
                "id": chunk["id"],
                "path": chunk["path"],
                "language": chunk["language"],
                "symbol": chunk["symbol"],
                "start_line": chunk["start_line"],
                "end_line": chunk["end_line"],
                "content": chunk["content"],
                "score": float(scores[index])
            })

        return results
