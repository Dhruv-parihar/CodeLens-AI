import time
from pathlib import Path

from backend.hybrid_search import HybridSearchEngine
from backend.graph_retrieval import GraphRetriever
from backend.context_builder import build_context
from backend.prompt_builder import build_prompt


class RAGEngine:

    def __init__(self, path):

        self.path = Path(path).resolve()

        if not self.path.is_dir():
            raise ValueError("Invalid repository path")

        self.search_engine = HybridSearchEngine(self.path)
        self.graph_retriever = None
        self.ready = False

    def refresh(self):

        self.ready = False
        stats = self.search_engine.refresh()
        self.graph_retriever = GraphRetriever(self.path)
        self.ready = True

        return stats

    def prepare(self, question, top_k=5,
                graph_depth=1, max_extra=5,
                token_budget=3000):

        if not question.strip():
            raise ValueError("Question cannot be empty")

        if not self.ready:
            raise RuntimeError("Refresh the repository first")

        if top_k <= 0 or token_budget <= 0:
            raise ValueError("Invalid retrieval settings")

        start = time.perf_counter()

        results = self.search_engine.search(
            question, top_k=top_k
        )

        expanded = self.graph_retriever.expand(
            results,
            depth=graph_depth,
            max_extra=max_extra
        )

        context = build_context(
            expanded,
            token_budget=token_budget
        )

        prompt = build_prompt(question, context)

        elapsed = (time.perf_counter() - start) * 1000

        return {
            "question": question,
            "repository": self.path.name,
            "messages": prompt["messages"],
            "sources": prompt["sources"],
            "has_evidence": bool(prompt["sources"]),
            "statistics": {
                "initial_results": len(results),
                "expanded_results": len(expanded),
                "included_chunks": context["included_chunks"],
                "skipped_chunks": context["skipped_chunks"],
                "context_tokens": context["tokens_used"],
                "estimated_prompt_tokens":
                    prompt["estimated_prompt_tokens"],
                "preparation_latency_ms": elapsed
            }
        }
