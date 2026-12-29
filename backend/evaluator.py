import json
import time
from statistics import mean

from backend.persistent_search import PersistentSearchEngine


def calculate_metrics(results, expected, k):

    expected = set(expected)
    retrieved = set()
    reciprocal_rank = 0.0

    for rank, result in enumerate(results[:k], 1):

        symbol = result["symbol"]

        if symbol in expected:

            retrieved.add(symbol)

            if reciprocal_rank == 0:
                reciprocal_rank = 1 / rank

    hits = len(retrieved)

    return {
        "precision": hits / k,
        "recall": hits / len(expected) if expected else 0,
        "hit": int(hits > 0),
        "reciprocal_rank": reciprocal_rank
    }


def evaluate(engine, dataset, top_k=5):

    if top_k <= 0 or not dataset:
        raise ValueError("Invalid evaluation settings")

    records = []

    for item in dataset:

        start = time.perf_counter()

        results = engine.search(
            item["query"], top_k=top_k
        )

        elapsed = (time.perf_counter() - start) * 1000

        metrics = calculate_metrics(
            results, item["expected"], top_k
        )

        records.append({
            "query": item["query"],
            "expected": item["expected"],
            "retrieved": [
                r["symbol"] for r in results
            ],
            **metrics,
            "latency_ms": elapsed
        })

    return {
        "queries": len(records),
        "top_k": top_k,
        "precision": mean(r["precision"] for r in records),
        "recall": mean(r["recall"] for r in records),
        "hit_rate": mean(r["hit"] for r in records),
        "mrr": mean(r["reciprocal_rank"] for r in records),
        "average_latency_ms": mean(
            r["latency_ms"] for r in records
        ),
        "details": records
    }


if __name__ == "__main__":

    path = input("Enter repository path: ").strip()
    dataset_path = input("Enter evaluation dataset: ").strip()

    with open(dataset_path, encoding="utf-8") as file:
        dataset = json.load(file)

    engine = PersistentSearchEngine(path)
    engine.refresh()

    # Warm up the embedding model before timing.
    engine.search("warmup", top_k=1)

    report = evaluate(engine, dataset)

    print(json.dumps(report, indent=4))
