import json

from backend.persistent_search import PersistentSearchEngine


def main():

    path = input("Enter repository path: ").strip()

    try:
        engine = PersistentSearchEngine(path)

    except ValueError as error:
        print(error)
        return

    print("\nSynchronising repository index...")

    stats = engine.refresh()

    print(json.dumps(stats, indent=4))

    if engine.count() == 0:
        print("No searchable chunks found.")
        return

    print("\nCodeLens Semantic Search")
    print("Commands: /refresh, /stats, /exit")

    while True:

        query = input("\nAsk about the code: ").strip()

        if query.lower() in ("/exit", "exit"):
            break

        if query == "/refresh":
            print(json.dumps(engine.refresh(), indent=4))
            continue

        if query == "/stats":
            print("Indexed chunks:", engine.count())
            continue

        if not query:
            continue

        results = engine.search(query, top_k=3)

        if not results:
            print("No results found.")
            continue

        for i, result in enumerate(results, 1):

            print(f"\n--- Result {i} ---")
            print(f"Score: {result['score']:.4f}")
            print(f"File: {result['path']}")
            print(f"Symbol: {result['symbol']}")
            print(
                f"Lines: {result['start_line']}"
                f"-{result['end_line']}"
            )

            print(result["content"])


if __name__ == "__main__":
    main()
