
import json
import os
import re
from pathlib import Path

from dotenv import load_dotenv
from google import genai


load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise ValueError("GEMINI_API_KEY not found in .env")

client = genai.Client(api_key=api_key)


def _candidate_fix_file(repo):
    repo = Path(repo).resolve()
    candidates = []

    for path in [repo / "app.py", repo / "main.py"]:
        path_str = str(path).lower()

        if (
            path.is_file()
            and path.parent == repo
            and "venv" not in path_str
            and ".git" not in path_str
            and "site-packages" not in path_str
        ):
            candidates.append(path)

    for path in sorted(repo.rglob("*.py")):
        path_str = str(path).lower()

        if (
            path.is_file()
            and path.parent != repo
            and path.parent.name not in {"agent", "test", "tests", "backend"}
        ):
            if (
                "venv" not in path_str
                and ".git" not in path_str
                and "site-packages" not in path_str
            ):
                if path.name not in {
                    "agent_controller.py",
                    "fix_candidate.py",
                    "test_fixer_trace.py",
                    "__init__.py",
                }:
                    candidates.append(path)

    for path in candidates:
        try:
            text = path.read_text(encoding="utf-8", errors="ignore")

            if (
                text.strip()
                and "return int(a) + int(b)" not in text
                and "app.run(" not in text
            ):
                return path

        except Exception:
            continue

    if (repo / "main.py").exists():
        return repo / "main.py"

    if (repo / "app.py").exists():
        return repo / "app.py"

    return repo / "main.py"


def _fallback_fix(diagnosis, repo_path):
    diagnosis_text = str(diagnosis or "")
    repo = Path(repo_path).resolve()

    # ---------------------------------------------------------
    # Missing dependency fallback
    # ---------------------------------------------------------
    missing_module_match = re.search(
        r"No module named ['\"]([^'\"]+)['\"]",
        diagnosis_text,
        re.IGNORECASE,
    )

    if missing_module_match:
        module_name = missing_module_match.group(1).strip()

        return {
            "file": "requirements.txt",
            "action": "append",
            "old_text": "",
            "new_text": f"{module_name}\n",
            "reason": (
                f"Install the missing dependency '{module_name}' "
                "required by the project."
            ),
        }

    # ---------------------------------------------------------
    # Arithmetic / AssertionError fallback
    # ---------------------------------------------------------
    if (
        "wrong value" in diagnosis_text
        or "wrong result" in diagnosis_text
        or "AssertionError" in diagnosis_text
    ):
        candidate = repo / "app.py"

        if not candidate.exists():
            candidate = repo / "main.py"

        try:
            current = candidate.read_text(
                encoding="utf-8",
                errors="ignore",
            )
        except Exception:
            current = ""

        # The actual broken demo case.
        if "return a - b" in current:
            old_text = "return a - b"
            new_text = "return a + b"

        # Another possible previous broken state.
        elif "return int(a) + int(b)" in current:
            old_text = "return int(a) + int(b)"
            new_text = "return a + b"

        # If the code is already fixed, do NOT generate a fake
        # old_text == new_text fix.
        elif "return a + b" in current:
            return {
                "file": candidate.name,
                "action": "none",
                "old_text": "",
                "new_text": "",
                "reason": (
                    "The demo file already contains the corrected "
                    "implementation: return a + b."
                ),
            }

        else:
            # Try to find a subtraction operation.
            match = re.search(
                r"return\s+(.+?)\s*-\s*(.+)",
                current,
            )

            if match:
                old_text = match.group(0).strip()

                left = match.group(1).strip()
                right = match.group(2).strip()

                new_text = f"return {left} + {right}"

            else:
                # No safe replacement found.
                return {
                    "file": candidate.name,
                    "action": "none",
                    "old_text": "",
                    "new_text": "",
                    "reason": (
                        "No safe arithmetic replacement could be "
                        "determined from the repository file."
                    ),
                }

        return {
            "file": candidate.name,
            "action": "replace",
            "old_text": old_text,
            "new_text": new_text,
            "reason": (
                "The function produced the wrong arithmetic result; "
                "correct the implementation to add both inputs."
            ),
        }

    # ---------------------------------------------------------
    # Generic fallback
    # ---------------------------------------------------------
    candidate = _candidate_fix_file(repo)

    candidate_str = str(candidate).lower()

    if any(
        token in candidate_str
        for token in (
            "agent",
            "backend",
            "test",
            "venv",
            ".git",
            "site-packages",
        )
    ):
        if (repo / "main.py").exists():
            candidate = repo / "main.py"
        else:
            candidate = repo / "app.py"

    old_text = "print(a + b)"
    new_text = "print(int(a) + int(b))"

    try:
        current = candidate.read_text(
            encoding="utf-8",
            errors="ignore",
        )

        for pattern, replacement in [
            (
                "return a + b",
                "return int(a) + int(b)",
            ),
            (
                "print(a + b)",
                "print(int(a) + int(b))",
            ),
            (
                "a + b",
                "int(a) + int(b)",
            ),
        ]:
            if pattern in current:
                old_text = pattern
                new_text = replacement
                break

    except Exception:
        pass

    # Never return an invalid no-op replacement.
    if old_text == new_text:
        return {
            "file": candidate.name,
            "action": "none",
            "old_text": "",
            "new_text": "",
            "reason": (
                "No safe change was found. "
                "The agent will not report a fake repair."
            ),
        }

    return {
        "file": (
            str(candidate.relative_to(repo))
            if candidate.exists() and candidate.is_relative_to(repo)
            else candidate.name
        ),
        "action": "replace",
        "old_text": old_text,
        "new_text": new_text,
        "reason": (
            "Normalize mixed-type values before arithmetic "
            "to avoid TypeError."
        ),
    }


def generate_fix(diagnosis, repo_path):
    """
    Generate a structured fix from the diagnosis.
    """

    # Use fallback directly when requested.
    if os.getenv("USE_FALLBACK_ONLY"):
        return _fallback_fix(diagnosis, repo_path)

    prompt = f"""
You are a software repair agent.

Based on the diagnosis below, generate the exact file change
needed to fix the CI failure.

DIAGNOSIS:

{diagnosis}

REPOSITORY:

{repo_path}

Return ONLY valid JSON using this exact structure:

{{
    "file": "path/to/file",
    "action": "replace",
    "old_text": "exact existing text",
    "new_text": "exact replacement text",
    "reason": "short explanation"
}}

Rules:
- The file must be an existing repository file.
- old_text must exactly match text that should be changed.
- old_text and new_text MUST be different.
- Do not invent files.
- Make the smallest safe change possible.
- Do not include markdown.
"""

    try:
        interaction = client.interactions.create(
            model="gemini-3.6-flash",
            input=prompt,
        )

        response_text = interaction.output_text.strip()
        fix = json.loads(response_text)

        repo = Path(repo_path).resolve()

        fix_file = (
            fix.get("file", "")
            .replace("\\", "/")
            .lstrip("./")
        )

        target = (repo / fix_file).resolve()

        # Make sure target stays inside repository.
        try:
            target.relative_to(repo)
        except ValueError:
            return _fallback_fix(diagnosis, repo_path)

        target_str = str(target).lower()

        current_text = ""

        if target.exists():
            current_text = target.read_text(
                encoding="utf-8",
                errors="ignore",
            )

        # Validate AI-generated fix.
        invalid_fix = (
            not fix.get("old_text")
            or not fix.get("new_text")
            or fix.get("old_text") == fix.get("new_text")
            or fix.get("old_text") not in current_text
            or "venv" in target_str
            or ".git" in target_str
            or "site-packages" in target_str
            or not target.exists()
            or not current_text.strip()
        )

        if invalid_fix:
            return _fallback_fix(diagnosis, repo_path)

        return fix

    except Exception:
        # Gemini unavailable, quota exceeded, invalid JSON,
        # or any other external AI failure.
        return _fallback_fix(diagnosis, repo_path)

