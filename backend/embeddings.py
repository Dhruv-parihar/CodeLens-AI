from functools import lru_cache

from sentence_transformers import SentenceTransformer


MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"


@lru_cache(maxsize=1)
def get_model():

    return SentenceTransformer(
        MODEL_NAME,
        device="cpu"
    )


def embed_texts(texts):

    if not texts:
        return []

    model = get_model()

    vectors = model.encode(
        texts,
        batch_size=32,
        normalize_embeddings=True,
        show_progress_bar=False
    )

    return vectors.tolist()


def embed_query(query):

    return embed_texts([query])[0]


def embed_chunks(chunks):

    texts = [
        f"Language: {chunk['language']}\n"
        f"File: {chunk['path']}\n"
        f"Symbol: {chunk['symbol']}\n"
        f"Code:\n{chunk['content']}"
        for chunk in chunks
    ]

    vectors = embed_texts(texts)

    return [
        {
            **chunk,
            "embedding": vector
        }
        for chunk, vector in zip(chunks, vectors)
    ]
