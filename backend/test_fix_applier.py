import tempfile
from pathlib import Path

from fix_applier import apply_fix


def test_apply_fix_handles_utf16_file(tmp_path):
    repo = Path(tmp_path)
    requirements = repo / "requirements.txt"
    requirements.write_text("flask\n", encoding="utf-16")

    fix = {
        "file": "requirements.txt",
        "old_text": "flask",
        "new_text": "flask\nrequests"
    }

    result = apply_fix(repo, fix)

    assert result["success"] is True
    assert requirements.read_text(encoding="utf-16") == "flask\nrequests\n"


def test_apply_fix_is_idempotent_when_already_applied(tmp_path):
    repo = Path(tmp_path)
    app_file = repo / "app.py"
    app_file.write_text("def add(a, b):\n    return a + b\n", encoding="utf-8")

    fix = {
        "file": "app.py",
        "old_text": "def add(a, b):\n    return a - b",
        "new_text": "def add(a, b):\n    return a + b"
    }

    result = apply_fix(repo, fix)

    assert result["success"] is True
    assert app_file.read_text(encoding="utf-8") == "def add(a, b):\n    return a + b\n"


def main():
    with tempfile.TemporaryDirectory() as tmpdir:
        repo = Path(tmpdir)
        requirements = repo / "requirements.txt"
        requirements.write_text("flask\n", encoding="utf-16")

        fix = {
            "file": "requirements.txt",
            "old_text": "flask",
            "new_text": "flask\nrequests"
        }

        result = apply_fix(repo, fix)

        print("\n================ FIX RESULT ================\n")
        print(result)

        print("\n================ UPDATED FILE ================\n")
        print(requirements.read_text(encoding="utf-16"))


if __name__ == "__main__":
    main()
