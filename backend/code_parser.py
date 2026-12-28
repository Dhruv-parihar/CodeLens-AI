import json
from pathlib import Path

from backend.parser import parse_python_file
from backend.java_parser import parse_java_file


PARSERS = {
    ".py": parse_python_file,
    ".java": parse_java_file
}


def parse_file(file_path):

    path = Path(file_path)
    extension = path.suffix.lower()

    parser = PARSERS.get(extension)

    if parser is None:
        return {
            "language": None,
            "functions": [],
            "classes": [],
            "imports": [],
            "calls": [],
            "errors": [
                f"Unsupported file type: {extension}"
            ]
        }

    return parser(path)


if __name__ == "__main__":
    path = input("Enter source file path: ").strip()

    result = parse_file(path)

    print(json.dumps(result, indent=4))
