import os
import json

IGNORE_DIRS = {
    ".git", "venv", ".venv", "node_modules",
    "__pycache__", "dist", "build", ".idea", "workspace", "reports"
}

LANGUAGES = {
    ".py": "Python",
    ".java": "Java",
    ".js": "JavaScript",
    ".ts": "TypeScript",
    ".jsx": "JavaScript",
    ".tsx": "TypeScript",
    ".cpp": "C++",
    ".c": "C",
    ".h": "C/C++ Header",
    ".html": "HTML",
    ".css": "CSS",
    ".sql": "SQL",
    ".md": "Markdown"
}


def scan_repository(path):

    if not os.path.isdir(path):
        print("Error: Invalid repository path.")
        return None

    report = {
        "total_files": 0,
        "total_lines": 0,
        "languages": {},
        "files": [],
        "errors": []
    }

    for root, dirs, files in os.walk(path):

        dirs[:] = [
            d for d in dirs if d not in IGNORE_DIRS
        ]

        for file in files:

            extension = os.path.splitext(file)[1].lower()

            if extension not in LANGUAGES:
                continue

            file_path = os.path.join(root, file)
            language = LANGUAGES[extension]

            relative_path = os.path.relpath(
                file_path, path
            ).replace(os.sep, "/")

            try:
                with open(file_path, "r", encoding="utf-8") as f:
                    lines = sum(1 for line in f)

            except (OSError, UnicodeError):
                report["errors"].append(relative_path)
                continue

            report["total_files"] += 1
            report["total_lines"] += lines

            report["languages"][language] = (
                report["languages"].get(language, 0) + 1
            )

            report["files"].append({
                "path": relative_path,
                "language": language,
                "lines": lines
            })

    return report


def display_report(report):
    if report is not None:
        print(json.dumps(report, indent=4))


if __name__ == "__main__":
    path = input("Enter repository path: ").strip()
    display_report(scan_repository(path))
