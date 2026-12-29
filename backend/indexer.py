from pathlib import Path

from backend.chunker import chunk_repository
from backend.embeddings import embed_chunks
from backend.vector_store import VectorStore


def index_repository(path, report=None):

    root = Path(path).resolve()

    if not root.is_dir():
        raise ValueError("Invalid repository path")

    chunks = chunk_repository(root, report=report)

    store = VectorStore(root)

    existing_ids = store.get_ids()

    current_ids = {
        chunk["id"] for chunk in chunks
    }

    new_ids = current_ids - existing_ids
    stale_ids = existing_ids - current_ids
    reused_ids = existing_ids & current_ids

    new_chunks = [
        chunk for chunk in chunks
        if chunk["id"] in new_ids
    ]

    if new_chunks:
        embedded = embed_chunks(new_chunks)
        store.add_chunks(embedded)

    if stale_ids:
        store.delete_chunks(stale_ids)

    return {
        "repository": root.name,
        "total_chunks": len(current_ids),
        "new_embeddings": len(new_ids),
        "reused_embeddings": len(reused_ids),
        "deleted_embeddings": len(stale_ids),
        "stored_embeddings": store.count()
    }
