from backend.diagnoser import diagnose
from backend.fixer import generate_fix


def test_diagnose_falls_back_without_gemini(monkeypatch):
    def boom(*args, **kwargs):
        raise RuntimeError("quota exceeded")

    monkeypatch.setattr("backend.diagnoser.client.interactions.create", boom)

    log = """
Traceback (most recent call last):
  File \"app.py\", line 3, in <module>
    print(a + b)
TypeError: unsupported operand type(s) for +: 'int' and 'str'
"""

    result = diagnose(log, "demo_repo")

    assert "TypeError" in result
    assert "unsupported operand type(s)" in result


def test_generate_fix_falls_back_without_gemini(monkeypatch):
    def boom(*args, **kwargs):
        raise RuntimeError("quota exceeded")

    monkeypatch.setattr("backend.fixer.client.interactions.create", boom)

    fix = generate_fix("TypeError: unsupported operand type(s) for +: 'int' and 'str'", "demo_repo")

    assert fix["file"] == "app.py"
    assert fix["action"] == "replace"
    assert "old_text" in fix
    assert "new_text" in fix


def test_missing_dependency_fallback_is_explicit():
    log = """
Traceback (most recent call last):
    File \"app.py\", line 3, in <module>
        import requests
ModuleNotFoundError: No module named 'requests'
"""

    failure = __import__("backend.analyzer", fromlist=["extract_failure"]).extract_failure(log)

    assert failure["error_type"] == "ModuleNotFoundError"
    assert "requests" in failure["error_message"]


def test_missing_dependency_fix_is_dependency_install_guidance():
    fix = __import__("backend.fixer", fromlist=["generate_fix"]).generate_fix(
        "ModuleNotFoundError: No module named 'requests'",
        "demo_repo",
    )

    assert fix["file"] == "requirements.txt"
    assert "requests" in fix["new_text"]
    assert "install" in fix["reason"].lower()


def test_missing_dependency_diagnosis_matches_fix(monkeypatch):
    monkeypatch.setenv("USE_FALLBACK_ONLY", "1")

    log = """
Traceback (most recent call last):
    File \"app.py\", line 3, in <module>
        import requests
ModuleNotFoundError: No module named 'requests'
"""

    diagnosis = __import__("backend.diagnoser", fromlist=["diagnose_failure"]).diagnose_failure(log, "demo_repo")
    fix = __import__("backend.fixer", fromlist=["generate_fix"]).generate_fix(diagnosis["diagnosis"], "demo_repo")

    diagnosis_text = diagnosis["diagnosis"].lower()
    assert "missing" in diagnosis_text
    assert "dependency" in diagnosis_text
    assert "requests" in diagnosis["diagnosis"]
    assert fix["file"] == "requirements.txt"
    assert "requests" in fix["new_text"]


def test_assertion_error_is_wrong_function_result_not_type_mismatch():
    log = """
FAILED test_app.py::test_add

E       assert -1 == 5
E        +  where -1 = add(2, 3)

test_app.py:5: AssertionError
"""

    diagnosis = __import__("backend.diagnoser", fromlist=["diagnose_failure"]).diagnose_failure(log, "demo_repo")
    fix = __import__("backend.fixer", fromlist=["generate_fix"]).generate_fix(diagnosis["diagnosis"], "demo_repo")

    diagnosis_text = diagnosis["diagnosis"].lower()
    assert "assertionerror" in diagnosis_text or "assert" in diagnosis_text
    assert "add(2, 3)" in diagnosis["diagnosis"] or "return 5" in diagnosis["diagnosis"]
    assert "type mismatch" not in diagnosis_text
    assert fix["file"] == "app.py"
    assert fix["new_text"] == "return a + b"
