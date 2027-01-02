from pathlib import Path

from backend.keyword_search import KeywordSearchEngine
from backend.persistent_search import PersistentSearchEngine


def reciprocal_rank_fusion(rankings, k=60):

    if k <= 0:
        raise ValueError("k must be positive")

    combined = {}

    for engine_name, results in rankings.items():

        seen = set()

        for rank, result in enumerate(results, 1):

            chunk_id = result["id"]

            if chunk_id in seen:
                continue

            seen.add(chunk_id)

            if chunk_id not in combined:

                combined[chunk_id] = {
                    **result,
                    "rrf_score": 0.0,
                    "rankings": {}
                }

            combined[chunk_id]["rrf_score"] += (
                1 / (k + rank)
            )

            combined[chunk_id]["rankings"][engine_name] = {
                "rank": rank,
                "score": result["score"]
            }

    results = sorted(
        combined.values(),
        key=lambda r: r["rrf_score"],
        reverse=True
    )

    for result in results:
        result["score"] = result["rrf_score"]

    return results


class HybridSearchEngine:

    def __init__(self, path):

        self.path = Path(path).resolve()

        self.semantic = PersistentSearchEngine(
            self.path
        )

        self.keyword = KeywordSearchEngine()

    def refresh(self):

        semantic_stats = self.semantic.refresh()

        keyword_count = self.keyword.index_repository(
            self.path
        )

        return {
            "semantic_index": semantic_stats,
            "keyword_chunks": keyword_count
        }

    def search(self, query, top_k=5):

        if not query.strip() or top_k <= 0:
            return []

        candidate_count = max(top_k * 3, 10)

        semantic_results = self.semantic.search(
            query, top_k=candidate_count
        )

        keyword_results = self.keyword.search(
            query, top_k=candidate_count
        )

        results = reciprocal_rank_fusion({
            "semantic": semantic_results,
            "keyword": keyword_results
        })

        return results[:top_k]
