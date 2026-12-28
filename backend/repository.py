import os
import re
import subprocess
import tempfile
from pathlib import Path

from backend.analyser import analyse_codebase
from backend.report import handle_report

WORKSPACE = Path(__file__).resolve().parent.parent / "workspace"


def is_github_url(url):
    pattern = r"https://github\.com/[\w.-]+/[\w.-]+/?"
    return bool(re.fullmatch(pattern, url))


def clone_repository(url, destination):
    subprocess.run(
        ["git", "clone", "--depth", "1",
         "--", url, str(destination)],
        check=True,
        timeout=120
    )


def temporary_analysis(url):
    with tempfile.TemporaryDirectory() as temp_dir:
        repo_path = Path(temp_dir) / "repo"

        print("Cloning temporary repository...")
        clone_repository(url, repo_path)
        handle_report(analyse_codebase(repo_path))

    print("\nTemporary repository removed.")


def persistent_analysis(url):
    owner, repo_name = url.rstrip("/").split("/")[-2:]
    repo_name = repo_name.removesuffix(".git")

    if owner in (".", "..") or repo_name in ("", ".", ".."):
        print("Error: Invalid repository name.")
        return

    repo_path = WORKSPACE / owner / repo_name

    if repo_path.exists():
        if not (repo_path / ".git").is_dir():
            print("Error: Destination already exists.")
            return

        print("Using existing local repository.")
    else:
        repo_path.parent.mkdir(parents=True, exist_ok=True)

        print("Cloning repository...")
        clone_repository(url, repo_path)

    handle_report(analyse_codebase(repo_path))

    print(f"\nRepository saved at: {repo_path}")


def analyse_repository(source):
    if os.path.isdir(source):
        handle_report(analyse_codebase(source))
        return

    if not is_github_url(source):
        print("Error: Invalid directory or GitHub URL.")
        return

    print("\nSelect storage mode:")
    print("1. Temporary analysis")
    print("2. Keep repository")

    choice = input("Enter choice (1/2): ").strip()

    try:
        if choice == "1":
            temporary_analysis(source)

        elif choice == "2":
            persistent_analysis(source)

        else:
            print("Error: Invalid choice.")

    except subprocess.CalledProcessError:
        print("Error: Git clone failed.")

    except subprocess.TimeoutExpired:
        print("Error: Cloning timed out.")

    except OSError as error:
        print(f"System error: {error}")


if __name__ == "__main__":
    source = input(
        "Enter repository path or GitHub URL: "
    ).strip()

    analyse_repository(source)
