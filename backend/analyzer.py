import re


def extract_failure(log):
    """
    Extract useful failure information from a raw CI log.
    """

    result = {
        "error_type": None,
        "error_message": None,
        "failed_command": None,
        "raw_error": None,
    }

    error_patterns = [
        r"(ModuleNotFoundError):\s*(.+)",
        r"(ImportError):\s*(.+)",
        r"(NameError):\s*(.+)",
        r"(SyntaxError):\s*(.+)",
        r"(TypeError):\s*(.+)",
        r"(ValueError):\s*(.+)",
        r"(AssertionError):\s*(.+)",
        r"(FileNotFoundError):\s*(.+)",
        r"(RuntimeError):\s*(.+)",
    ]

    for pattern in error_patterns:
        match = re.search(
            pattern,
            log,
            re.IGNORECASE | re.MULTILINE
        )

        if match:
            result["error_type"] = match.group(1)
            result["error_message"] = match.group(2).strip()
            result["raw_error"] = match.group(0).strip()
            break

    # Handle pytest assertion failures such as:
    # E       assert -1 == 5
    if result["error_message"] is None:
        assertion_match = re.search(
            r"^\s*E\s+assert\s+(.+)$",
            log,
            re.MULTILINE
        )

        if assertion_match:
            result["error_type"] = "AssertionError"
            result["error_message"] = assertion_match.group(1).strip()
            result["raw_error"] = assertion_match.group(0).strip()

    command_match = re.search(
        r"(?:Running|run|command).*?(pytest|python|npm|yarn)",
        log,
        re.IGNORECASE,
    )

    if command_match:
        result["failed_command"] = command_match.group(1).lower()

    return result