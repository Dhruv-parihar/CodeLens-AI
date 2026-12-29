from pathlib import Path

from backend.indexer import index_repository
from backend.embeddings import embed_query
from backend.vector_store import VectorStore


class PersistentSearchEngine:

    def __init__(self, path):

        self.path = Path(path).resolve()

        if not self.path.is_dir():
            raise ValueError("Invalid repository path")

        self.store = VectorStore(self.path)

    def refresh(self):

        return index_repository(self.path)

    def search(self, query, top_k=5):

        if not query.strip() or top_k <= 0:
            return []

        if self.store.count() == 0:
            return []

        vector = embed_query(query)

        return self.store.search(vector, top_k)

    def count(self):

        return self.store.count()
