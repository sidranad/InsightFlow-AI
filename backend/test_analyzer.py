from analyzer import extract_failure


def test_extract_failure_from_module_not_found_log():
    log = """
Running pytest...

Installing dependencies...
WARNING: Some package warning

ERROR
ModuleNotFoundError: No module named 'requests'

Process completed with exit code 1
"""

    result = extract_failure(log)

    assert result["error_type"] == "ModuleNotFoundError"
    assert result["error_message"] == "No module named 'requests'"
    assert result["failed_command"] == "pytest"
    assert "ModuleNotFoundError" in result["raw_error"]


def test_extract_failure_from_name_error_log():
    log = """
Running python app.py

Traceback (most recent call last):
  File "app.py", line 5, in <module>
    print(name)
NameError: name 'name' is not defined
"""

    result = extract_failure(log)

    assert result["error_type"] == "NameError"
    assert "name 'name' is not defined" in result["error_message"]
    assert result["failed_command"] == "python"