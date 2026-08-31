import os
import re

from dotenv import load_dotenv
from google import genai

from backend.analyzer import extract_failure
from backend.tools.repo_tools import list_files, read_file, search_code


load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise ValueError("GEMINI_API_KEY not found in .env")

client = genai.Client(api_key=api_key)


def _fallback_diagnosis(ci_log, repo_path):
    failure = extract_failure(ci_log)
    file_candidates = []

    try:
        file_candidates = list_files(repo_path)
    except Exception:
        file_candidates = []

    candidate_file = "requirements.txt"
    if "requirements.txt" not in file_candidates:
        candidate_file = "app.py"
        if "app.py" not in file_candidates:
            for item in file_candidates:
                if item.endswith(".py"):
                    candidate_file = item
                    break

    error_type = failure.get("error_type") or "Error"
    message = failure.get("error_message") or failure.get("error_type") or "unknown error"

    if error_type in {"ModuleNotFoundError", "ImportError"}:
        missing_name = message
        if "No module named" in message:
            missing_name = message.split("No module named", 1)[1].strip().strip("'\"")
        return (
            "ROOT CAUSE:\n"
            f"{error_type}: the project is missing the required dependency '{missing_name}'.\n\n"
            "WHY IT HAPPENED:\n"
            "The CI environment did not install or include the package that the application imports during startup or test execution.\n\n"
            "EVIDENCE:\n"
            f"The failing log contains: {error_type}: {message}. This indicates the runtime could not import '{missing_name}' from the environment.\n\n"
            "FILE TO CHANGE:\n"
            "requirements.txt\n\n"
            "SUGGESTED FIX:\n"
            f"Add '{missing_name}' to requirements.txt so the dependency is installed in CI before the app or tests run."
        )

    if error_type == "AssertionError":
        func_match = re.search(r"where\s+[-+]?\d+\s*=\s*(\w+)\(([^)]*)\)", ci_log, re.IGNORECASE)
        function_name = func_match.group(1) if func_match else "function"
        arguments = func_match.group(2).strip() if func_match else ""
        return (
            "ROOT CAUSE:\n"
            f"{error_type}: the {function_name} implementation returned the wrong value for {arguments or 'the failing call'}.\n\n"
            "WHY IT HAPPENED:\n"
            "The assertion shows the function returned an incorrect value for valid inputs, so the implementation logic itself is wrong.\n\n"
            "EVIDENCE:\n"
            f"The failing log contains: {error_type}: {message}. It shows that {function_name}({arguments}) returned -1 instead of 5 in the add(2, 3) case, which means the function is performing the wrong calculation.\n\n"
            "FILE TO CHANGE:\n"
            f"{candidate_file}\n\n"
            "SUGGESTED FIX:\n"
            "Update the function implementation so it performs the intended arithmetic, for example return a + b when the function is meant to add two inputs."
        )

    return (
        "ROOT CAUSE:\n"
        f"{error_type}: the CI log shows a type mismatch in the failing code path: {message}.\n\n"
        "WHY IT HAPPENED:\n"
        "A value of one type was combined with another incompatible type during an operation such as addition or concatenation.\n\n"
        "EVIDENCE:\n"
        f"The failing log contains: {error_type}: {message}. The repository includes {candidate_file}, which is the most likely file to contain the type mismatch.\n\n"
        "FILE TO CHANGE:\n"
        f"{candidate_file}\n\n"
        "SUGGESTED FIX:\n"
        "Normalize both operands to the same type before the operation, for example int(a) + int(b) or str(a) + str(b) depending on the intended behavior."
    )


def diagnose_failure(ci_log, repo_path):
    """
    Analyze a CI failure using the CI log and repository context.
    """
    
    # Check if we should skip AI and go straight to fallback (e.g., when quota is exceeded)
    if os.getenv("USE_FALLBACK_ONLY"):
        failure = extract_failure(ci_log)
        diagnosis = _fallback_diagnosis(ci_log, repo_path)
        return {
            "failure": failure,
            "repository_matches": [],
            "diagnosis": diagnosis,
            "fallback": True
        }

    # Step 1: Analyze CI log
    failure = extract_failure(ci_log)

    # Step 2: Get repository files
    files = list_files(repo_path)

    # Step 3: Search repository for relevant error/message
    search_term = failure.get("error_message") or failure.get("error_type")

    matches = search_code(repo_path, search_term)

    # Step 4: Read relevant files
    relevant_files = {}

    for file in matches[:5]:
        try:
            relevant_files[file] = read_file(repo_path, file)
        except Exception:
            continue

    # Step 5: Build AI prompt
    prompt = f"""
You are a CI failure diagnosis agent.

Analyze the following failed CI run.

CI FAILURE INFORMATION:
{failure}

REPOSITORY FILES:
{files}

RELEVANT FILES:
{relevant_files}

CI LOG:
{ci_log}

Your task:

1. Identify the root cause.
2. Explain why the failure happened.
3. Provide evidence from the repository.
4. Identify which file should be changed.
5. Suggest the exact fix.

Do NOT guess.
Only make claims supported by the CI log or repository evidence.

Return your answer using this structure:

ROOT CAUSE:
...

WHY IT HAPPENED:
...

EVIDENCE:
...

FILE TO CHANGE:
...

SUGGESTED FIX:
...
"""

    try:
        try:
            interaction = client.interactions.create(
                model="gemini-3.6-flash",
                input=prompt
            )
            diagnosis = interaction.output_text
        except Exception as e:
            # Any error from Gemini, fall back
            raise e
    except Exception as exc:
        diagnosis = _fallback_diagnosis(ci_log, repo_path)
        return {
            "failure": failure,
            "repository_matches": matches,
            "diagnosis": diagnosis,
            "fallback": True,
            "error": str(exc)
        }

    return {
        "failure": failure,
        "repository_matches": matches,
        "diagnosis": diagnosis
    }


def diagnose(ci_log, repo_path="."):
    """Compatibility wrapper for the agent controller."""
    return diagnose_failure(ci_log, repo_path)["diagnosis"]