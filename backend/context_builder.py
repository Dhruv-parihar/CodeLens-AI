import json
from functools import lru_cache

import tiktoken


@lru_cache(maxsize=1)
def get_tokenizer():
    return tiktoken.get_encoding("cl100k_base")


def count_tokens(text):
    return len(
        get_tokenizer().encode(
            text, disallowed_special=()
        )
    )


def format_source(chunk, citation_id):

    return json.dumps({
        "citation": citation_id,
        "file": chunk["path"],
        "symbol": chunk["symbol"],
        "start_line": chunk["start_line"],
        "end_line": chunk["end_line"],
        "language": chunk["language"],
        "content": chunk["content"]
    }, ensure_ascii=False)


def build_context(results, token_budget=3000):

    if token_budget <= 0:
        raise ValueError("Token budget must be positive")

    selected = []
    sources = []
    seen = set()
    skipped = 0
    context = ""

    for chunk in results:

        if chunk["id"] in seen:
            continue

        seen.add(chunk["id"])

        citation_id = f"S{len(selected) + 1}"

        block = format_source(chunk, citation_id)

        candidate = "\n\n".join(selected + [block])

        if count_tokens(candidate) > token_budget:
            skipped += 1
            continue

        selected.append(block)
        context = candidate

        sources.append({
            "citation": citation_id,
            "path": chunk["path"],
            "symbol": chunk["symbol"],
            "start_line": chunk["start_line"],
            "end_line": chunk["end_line"],
            "retrieval_type": chunk.get(
                "retrieval_type", "search"
            )
        })

    return {
        "context": context,
        "sources": sources,
        "tokens_used": count_tokens(context),
        "token_budget": token_budget,
        "included_chunks": len(selected),
        "skipped_chunks": skipped
    }
