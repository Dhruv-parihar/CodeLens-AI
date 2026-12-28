import ast
import json
import tokenize


class CodeVisitor(ast.NodeVisitor):

    def __init__(self):
        self.functions = []
        self.classes = []
        self.imports = []
        self.calls = []
        self.scope = []

    def extract_parameters(self, node):
        args = node.args

        parameters = (
            args.posonlyargs + args.args + args.kwonlyargs
        )

        if args.vararg:
            parameters.append(args.vararg)

        if args.kwarg:
            parameters.append(args.kwarg)

        return [
            {
                "name": arg.arg,
                "type": ast.unparse(arg.annotation)
                if arg.annotation else None
            }
            for arg in parameters
        ]

    def visit_FunctionDef(self, node):

        qualified_name = ".".join(
            self.scope + [node.name]
        )

        self.functions.append({
            "name": node.name,
            "qualified_name": qualified_name,
            "parameters": self.extract_parameters(node),
            "return_type": ast.unparse(node.returns)
            if node.returns else None,
            "start_line": node.lineno,
            "end_line": node.end_lineno,
            "docstring": ast.get_docstring(node),
            "async": isinstance(node, ast.AsyncFunctionDef)
        })

        self.scope.append(node.name)
        self.generic_visit(node)
        self.scope.pop()

    visit_AsyncFunctionDef = visit_FunctionDef

    def visit_ClassDef(self, node):

        self.classes.append({
            "name": node.name,
            "qualified_name": ".".join(
                self.scope + [node.name]
            ),
            "parents": [
                ast.unparse(base) for base in node.bases
            ],
            "start_line": node.lineno,
            "end_line": node.end_lineno,
            "docstring": ast.get_docstring(node)
        })

        self.scope.append(node.name)
        self.generic_visit(node)
        self.scope.pop()

    def visit_Call(self, node):
        caller = ".".join(self.scope) or "<module>"

        self.calls.append({
            "caller": caller,
            "callee": ast.unparse(node.func),
            "line": node.lineno
        })

        self.generic_visit(node)

    def visit_Import(self, node):
        for item in node.names:
            self.imports.append({
                "module": item.name,
                "alias": item.asname,
                "line": node.lineno
            })

    def visit_ImportFrom(self, node):
        for item in node.names:
            self.imports.append({
                "module": "." * node.level + (node.module or ""),
                "name": item.name,
                "alias": item.asname,
                "line": node.lineno
            })


def parse_python_file(file_path):

    try:
        with tokenize.open(file_path) as file:
            source = file.read()

        tree = ast.parse(source)

        visitor = CodeVisitor()
        visitor.visit(tree)

        return {
            "language": "Python",
            "functions": visitor.functions,
            "classes": visitor.classes,
            "imports": visitor.imports,
            "calls": visitor.calls,
            "errors": []
        }

    except (OSError, SyntaxError, UnicodeError) as error:
        return {
            "language": "Python",
            "functions": [],
            "classes": [],
            "imports": [],
            "calls": [],
            "errors": [str(error)]
        }


if __name__ == "__main__":
    path = input("Enter Python file path: ").strip()

    result = parse_python_file(path)

    print(json.dumps(result, indent=4))
