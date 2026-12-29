import hashlib
from pathlib import Path

import chromadb


DATABASE_DIR = (
    Path(__file__).resolve().parent.parent / "vector_db"
)


class VectorStore:

    def __init__(self, repository_path):

        self.repository_path = str(
            Path(repository_path).resolve()
        )

        repository_id = hashlib.sha256(
            self.repository_path.encode("utf-8")
        ).hexdigest()[:32]

        self.client = chromadb.PersistentClient(
            path=str(DATABASE_DIR)
        )

        self.collection_name = f"repo_{repository_id}"

        self.collection = self.client.get_or_create_collection(
            name=self.collection_name,
            embedding_function=None,
            metadata={"hnsw:space": "cosine"}
        )

    def add_chunks(self, chunks):

        if not chunks:
            return

        self.collection.upsert(
            ids=[c["id"] for c in chunks],

            embeddings=[
                c["embedding"] for c in chunks
            ],

            documents=[
                c["content"] for c in chunks
            ],

            metadatas=[
                {
                    "path": c["path"],
                    "language": c["language"],
                    "symbol": c["symbol"],
                    "kind": c["kind"],
                    "start_line": c["start_line"],
                    "end_line": c["end_line"]
                }
                for c in chunks
            ]
        )

    def search(self, query_vector, top_k=5):

        count = self.collection.count()

        if count == 0 or top_k <= 0:
            return []

        results = self.collection.query(
            query_embeddings=[query_vector],
            n_results=min(top_k, count),
            include=[
                "documents",
                "metadatas",
                "distances"
            ]
        )

        return [
            {
                "id": chunk_id,
                **metadata,
                "content": document,
                "score": 1 - distance
            }

            for chunk_id, metadata, document, distance
            in zip(
                results["ids"][0],
                results["metadatas"][0],
                results["documents"][0],
                results["distances"][0]
            )
        ]

    def count(self):
        return self.collection.count()

    def get_ids(self):
        result = self.collection.get(include=[])
        return set(result["ids"])

    def delete_chunks(self, ids):
        if ids:
            self.collection.delete(ids=list(ids))
