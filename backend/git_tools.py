import subprocess


def get_git_diff(repo_path):
    """
    Return the current Git diff of the repository.
    """

    result = subprocess.run(
        ["git", "diff"],
        cwd=repo_path,
        capture_output=True,
        text=True
    )

    if result.returncode != 0:
        raise RuntimeError(
            f"Git diff failed: {result.stderr}"
        )

    return result.stdout