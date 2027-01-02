import json

from backend.rag_engine import RAGEngine


def main():

    path = input("Enter repository path: ").strip()

    engine = RAGEngine(path)

    print("\nPreparing repository...")
    engine.refresh()

    print("\nCodeLens RAG Engine")
    print("Commands: /refresh, /exit")

    while True:

        question = input("\nAsk about the code: ").strip()

        if question.lower() in ("exit", "/exit"):
            break

        if question == "/refresh":
            print(json.dumps(engine.refresh(), indent=4))
            continue

        if not question:
            continue

        result = engine.prepare(question)

        print("\n--- Retrieval statistics ---")
        print(json.dumps(result["statistics"], indent=4))

        print("\n--- Retrieved sources ---")

        for source in result["sources"]:

            print(
                f"[{source['citation']}]",
                source["path"],
                "|", source["symbol"],
                "| Lines:", source["start_line"],
                "-", source["end_line"]
            )

        if not result["has_evidence"]:
            print("\nNo supporting evidence found.")
        else:
            print("\nPrompt prepared successfully.")
            print("LLM integration pending.")


if __name__ == "__main__":
    main()
