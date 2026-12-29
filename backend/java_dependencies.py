import re


def build_java_index(symbols):

    index = {}

    for file in symbols:

        if file["language"] != "Java":
            continue

        package = file.get("package") or ""

        for cls in file["classes"]:

            name = cls["qualified_name"]

            full_name = (
                f"{package}.{name}" if package else name
            )

            index.setdefault(full_name, set()).add(
                file["path"]
            )

    return index


def resolve_java_import(statement, index):

    statement = statement.strip()

    static = bool(
        re.match(r"import\s+static\s+", statement)
    )

    name = re.sub(
        r"^import\s+(static\s+)?", "", statement
    ).rstrip(";").strip()

    if static:
        name = name.rsplit(".", 1)[0]

    if not static and name.endswith(".*"):

        package = name[:-2]
        matches = set()

        for cls, paths in index.items():
            if cls.rpartition(".")[0] == package:
                matches.update(paths)

        return sorted(matches)

    return sorted(index.get(name, set()))


def add_java_dependencies(graph, symbols, unresolved):

    index = build_java_index(symbols)

    for file in symbols:

        if file["language"] != "Java":
            continue

        source = file["path"]

        for item in file["imports"]:

            statement = item["statement"]

            targets = resolve_java_import(
                statement, index
            )

            if targets:

                for target in targets:
                    if source != target:
                        graph.add_edge(
                            source,
                            target,
                            relationship="imports"
                        )

            else:

                category = (
                    "java_platform"
                    if re.match(
                        r"import\s+(static\s+)?java\.",
                        statement
                    )
                    else "unresolved"
                )

                unresolved.append({
                    "file": source,
                    "module": statement,
                    "category": category
                })
