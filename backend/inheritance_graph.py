import re
import networkx as nx


def split_types(text):
    if not text:
        return []

    text = re.sub(r"^(extends|implements)\s+", "", text.strip())

    # Split only outside generic type arguments
    result = []
    current = []
    depth = 0

    for char in text:
        if char == "<":
            depth += 1
        elif char == ">":
            depth -= 1

        if char == "," and depth == 0:
            result.append("".join(current).strip())
            current = []
        else:
            current.append(char)

    if current:
        result.append("".join(current).strip())

    return result


def extract_parents(cls, language):

    parents = []

    if language == "Python":
        for parent in cls.get("parents", []):
            parents.append((parent, "inherits"))

    elif language == "Java":

        for parent in split_types(cls.get("superclass")):
            parents.append((parent, "extends"))

        for interface in split_types(cls.get("interfaces")):
            parents.append((interface, "implements"))

    return parents


def build_inheritance_graph(report):

    graph = nx.DiGraph()
    symbols = report["intelligence"]["symbols"]

    index = {}
    declarations = []

    for file in symbols:

        path = file["path"]
        language = file["language"]

        for cls in file["classes"]:

            name = cls["qualified_name"]
            line = cls["start_line"]
            node_id = f"{path}::{name}@{line}"

            graph.add_node(
                node_id,
                name=cls["name"],
                file=path,
                language=language,
                external=False,
                line=line
            )

            index.setdefault(
                (path, name), []
            ).append(node_id)

            declarations.append(
                (node_id, path, language, cls)
            )

    for source, path, language, cls in declarations:

        for parent, relationship in extract_parents(
            cls, language
        ):

            parent_name = parent.split("<", 1)[0]
            parent_name = parent_name.split("[", 1)[0]
            parent_name = parent_name.strip()

            targets = index.get(
                (path, parent_name), []
            )

            if len(targets) == 1:
                target = targets[0]

            else:
                target = f"unresolved::{language}::{path}::{parent_name}"

                graph.add_node(
                    target,
                    name=parent_name,
                    language=language,
                    external=None,
                    resolved=False
                )

            graph.add_edge(
                source,
                target,
                relationship=relationship
            )

    return graph
