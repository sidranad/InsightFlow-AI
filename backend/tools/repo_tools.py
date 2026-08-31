from pathlib import Path


def list_files(repo_path):
    """
    List files inside a repository.
    """

    repo = Path(repo_path)

    if not repo.exists():
        raise FileNotFoundError(f"Repository not found: {repo_path}")

    files = []

    for path in repo.rglob("*"):
        if path.is_file() and ".git" not in path.parts:
            files.append(path.relative_to(repo).as_posix())

    return files


def read_file(repo_path, file_path):
    """
    Read a file from the repository.
    """

    repo = Path(repo_path)
    target = repo / file_path

    if not target.exists():
        raise FileNotFoundError(f"File not found: {file_path}")

    return target.read_text(encoding="utf-8")


def search_code(repo_path, keyword):
    """
    Search for a keyword inside repository files.
    """

    repo = Path(repo_path)
    matches = []

    for path in repo.rglob("*"):
        if (
            path.is_file()
            and ".git" not in path.parts
            and ".venv" not in path.parts
        ):
            try:
                content = path.read_text(encoding="utf-8")

                if keyword.lower() in content.lower():
                    matches.append(path.relative_to(repo).as_posix())

            except (UnicodeDecodeError, PermissionError):
                continue

    return matches