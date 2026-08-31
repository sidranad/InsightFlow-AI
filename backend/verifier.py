import subprocess
import sys


def run_tests(repo_path):
    """
    Run the project's test suite using the same Python interpreter
    that is executing this script.
    """

    result = subprocess.run(
        [sys.executable, "-m", "pytest"],
        cwd=repo_path,
        capture_output=True,
        text=True
    )

    return {
        "success": result.returncode == 0,
        "return_code": result.returncode,
        "stdout": result.stdout,
        "stderr": result.stderr
    }


def verify_fix(repo_path="."):
    """Return True when the project test suite passes."""
    return run_tests(repo_path)["success"]