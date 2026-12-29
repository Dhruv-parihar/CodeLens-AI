import hashlib
from pathlib import Path

from backend.analyser import analyse_codebase


MAX_LINES = 40
OVERLAP = 10


def create_chunk(path, language, name, kind,
                 start, end, lines):

    content = "\n".join(lines[start - 1:end])

    identifier = f"{path}:{name}:{start}:{end}:{content}"

    chunk_id = hashlib.sha256(
        identifier.encode("utf-8")
    ).hexdigest()

    return {
        "id": chunk_id,
        "path": path,
        "language": language,
        "symbol": name,
        "kind": kind,
        "start_line": start,
        "end_line": end,
        "content": content
    }


def split_region(path, language, name, kind,
                 start, end, lines,
                 max_lines, overlap):

    chunks = []
    current = start

    while current <= end:

        stop = min(current + max_lines - 1, end)

        chunks.append(create_chunk(
            path, language, name, kind,
            current, stop, lines
        ))

        if stop == end:
            break

        current = stop - overlap + 1

    return chunks


def chunk_repository(path, report=None,
                     max_lines=MAX_LINES,
                     overlap=OVERLAP):

    if max_lines <= 0 or not 0 <= overlap < max_lines:
        raise ValueError("Invalid chunk size or overlap")

    root = Path(path).resolve()

    if report is None:
        report = analyse_codebase(root)

    if report is None:
        return []

    chunks = []

    symbols = {
        item["path"]: item
        for item in report["intelligence"]["symbols"]
    }

    for file in report["files"]:

        relative_path = file["path"]
        language = file["language"]

        try:
            file_path = (root / relative_path).resolve()

            if not file_path.is_relative_to(root):
                continue

            lines = file_path.read_text(
                encoding="utf-8"
            ).splitlines()

        except (OSError, UnicodeError):
            continue

        covered = set()

        parsed = symbols.get(relative_path, {})

        for function in parsed.get("functions", []):

            start = function["start_line"]
            end = function["end_line"]

            if not 1 <= start <= end <= len(lines):
                continue

            name = function["qualified_name"]

            chunks.extend(split_region(
                relative_path, language,
                name, "function",
                start, end, lines,
                max_lines, overlap
            ))

            covered.update(range(start, end + 1))

        # Preserve source outside function boundaries
        current = 1

        while current <= len(lines):

            if current in covered:
                current += 1
                continue

            start = current

            while (
                current <= len(lines)
                and current not in covered
            ):
                current += 1

            end = current - 1

            if not any(
                line.strip()
                for line in lines[start - 1:end]
            ):
                continue

            chunks.extend(split_region(
                relative_path, language,
                "<file_context>", "context",
                start, end, lines,
                max_lines, overlap
            ))

    return chunks
