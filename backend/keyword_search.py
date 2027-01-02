import re

from rank_bm25 import BM25Okapi
from backend.chunker import chunk_repository


def tokenize_code(text):

    text = re.sub(
        r"([A-Z]+)([A-Z][a-z])",
        r"\1 \2",
        text
    )

    text = re.sub(
        r"([a-z0-9])([A-Z])",
        r"\1 \2",
        text
    )

    text = text.replace("_", " ")

    return re.findall(
        r"[a-zA-Z0-9]+",
        text.lower()
    )


class KeywordSearchEngine:

    def __init__(self):
        self.chunks = []
        self.bm25 = None

    def index_repository(self, path):

        self.chunks = chunk_repository(path)

        if not self.chunks:
            self.bm25 = None
            return 0

        documents = [
            tokenize_code(
                chunk["path"] + " " +
                chunk["symbol"] + " " +
                chunk["content"]
            )
            for chunk in self.chunks
        ]

        if not any(documents):
            self.bm25 = None
            return 0

        self.bm25 = BM25Okapi(documents)

        return len(self.chunks)

    def search(self, query, top_k=5):

        if self.bm25 is None or top_k <= 0:
            return []

        tokens = tokenize_code(query)

        if not tokens:
            return []

        scores = self.bm25.get_scores(tokens)

        indices = sorted(
            range(len(scores)),
            key=lambda i: scores[i],
            reverse=True
        )

        results = []

        for i in indices[:top_k]:

            if scores[i] <= 0:
                continue

            results.append({
                **self.chunks[i],
                "score": float(scores[i])
            })

        return results
