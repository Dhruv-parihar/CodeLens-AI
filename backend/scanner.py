import os

IGNORE_DIRS = {
    ".git", "venv", ".venv", "node_modules",
    "__pycache__", "dist", "build", ".idea"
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
        return

    total_files = 0
    total_lines = 0
    language_count = {}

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

            try:
                with open(file_path, "r", encoding="utf-8") as f:
                    lines = sum(1 for line in f)

            except (OSError, UnicodeError):
                print(f"Unable to read: {file_path}")
                continue

            total_files += 1
            total_lines += lines

            language_count[language] = (
                language_count.get(language, 0) + 1
            )

            print(f"{file} | {language} | {lines} lines")

    print("\n--- Repository Summary ---")
    print(f"Total files: {total_files}")
    print(f"Total lines: {total_lines}")

    print("\nLanguages:")

    for language, count in language_count.items():
        print(f"{language}: {count} file(s)")


if __name__ == "__main__":
    path = input("Enter repository path: ").strip()
    scan_repository(path)
