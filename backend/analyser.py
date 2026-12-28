import json
from pathlib import Path

from backend.scanner import scan_repository
from backend.code_parser import parse_file, PARSERS


def analyse_codebase(path):

    root = Path(path).resolve()
    report = scan_repository(root)

    if report is None:
        return None

    report["repository"] = root.name

    report["intelligence"] = {
        "parsed_files": 0,
        "skipped_files": 0,
        "total_functions": 0,
        "total_classes": 0,
        "total_imports": 0,
        "total_calls": 0,
        "symbols": [],
        "errors": []
    }

    intelligence = report["intelligence"]

    for file in report["files"]:

        file_path = root / file["path"]

        if file_path.suffix.lower() not in PARSERS:
            intelligence["skipped_files"] += 1
            continue

        result = parse_file(file_path)
        result["path"] = file["path"]

        intelligence["parsed_files"] += 1
        intelligence["total_functions"] += len(result["functions"])
        intelligence["total_classes"] += len(result["classes"])
        intelligence["total_imports"] += len(result["imports"])
        intelligence["total_calls"] += len(result["calls"])

        intelligence["symbols"].append(result)

        for error in result["errors"]:
            intelligence["errors"].append({
                "file": file["path"],
                "error": error
            })

    return report


if __name__ == "__main__":
    path = input("Enter repository path: ").strip()
    report = analyse_codebase(path)

    if report is not None:
        print(json.dumps(report, indent=4))
