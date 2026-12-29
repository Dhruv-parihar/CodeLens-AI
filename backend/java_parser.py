import json
from pathlib import Path

from tree_sitter import Language, Parser
import tree_sitter_java


JAVA_LANGUAGE = Language(tree_sitter_java.language())


def get_text(node):
    if node is None:
        return None

    return node.text.decode("utf-8")


def parse_java_file(file_path):

    report = {
        "language": "Java",
        "package": None,
        "functions": [],
        "classes": [],
        "imports": [],
        "calls": [],
        "errors": []
    }

    try:
        source = Path(file_path).read_bytes()
        source.decode("utf-8")

        parser = Parser(JAVA_LANGUAGE)
        tree = parser.parse(source)

    except (OSError, UnicodeError) as error:
        report["errors"].append(str(error))
        return report

    if tree.root_node.has_error:
        report["errors"].append(
            "Syntax errors detected in Java source."
        )

    def visit(node, scope):

        current_scope = scope

        if node.type in (
            "class_declaration",
            "interface_declaration",
            "enum_declaration",
            "record_declaration"
        ):

            name = get_text(
                node.child_by_field_name("name")
            )

            if name:
                current_scope = scope + [name]

                report["classes"].append({
                    "name": name,
                    "qualified_name": ".".join(current_scope),
                    "kind": node.type,
                    "superclass": get_text(
                        node.child_by_field_name("superclass")
                    ),
                    "interfaces": get_text(
                        node.child_by_field_name("interfaces")
                    ),
                    "start_line": node.start_point.row + 1,
                    "end_line": node.end_point.row + 1
                })

        elif node.type in (
            "method_declaration",
            "constructor_declaration"
        ):

            name = get_text(
                node.child_by_field_name("name")
            )

            if name:
                current_scope = scope + [name]

                report["functions"].append({
                    "name": name,
                    "qualified_name": ".".join(current_scope),
                    "kind": node.type,
                    "parameters": get_text(
                        node.child_by_field_name("parameters")
                    ),
                    "return_type": get_text(
                        node.child_by_field_name("type")
                    ),
                    "start_line": node.start_point.row + 1,
                    "end_line": node.end_point.row + 1
                })

        elif node.type == "package_declaration":
            report["package"] = get_text(node).removeprefix("package ").rstrip(";").strip()

        elif node.type == "import_declaration":

            report["imports"].append({
                "statement": get_text(node),
                "line": node.start_point.row + 1
            })

        elif node.type == "method_invocation":

            name = get_text(
                node.child_by_field_name("name")
            )

            obj = get_text(
                node.child_by_field_name("object")
            )

            if name:
                callee = f"{obj}.{name}" if obj else name

                report["calls"].append({
                    "caller": ".".join(scope) or "<module>",
                    "callee": callee,
                    "line": node.start_point.row + 1
                })

        for child in node.named_children:
            visit(child, current_scope)

    visit(tree.root_node, [])

    return report


if __name__ == "__main__":
    path = input("Enter Java file path: ").strip()

    result = parse_java_file(path)

    print(json.dumps(result, indent=4))
