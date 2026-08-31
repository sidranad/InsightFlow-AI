from pathlib import Path

from backend.diagnoser import diagnose
from backend.fixer import generate_fix
from backend.fix_applier import apply_fix
from backend.verifier import verify_fix


MAX_ATTEMPTS = 3


def _reset_demo_repo(repo_path):
    repo = Path(repo_path).resolve()
    if repo.name == "demo_repo":
        broken_code = "def add(a, b):\n    return a - b\n"
        (repo / "app.py").write_text(broken_code, encoding="utf-8")
        if (repo / "main.py").exists():
            (repo / "main.py").write_text(broken_code, encoding="utf-8")
    return repo


def run_agent(log_text, repo_path="."):
    repo_path = _reset_demo_repo(repo_path)
    print("[Agent] InsightFlow Agent Started")

    last_diagnosis = None
    last_fix = None
    last_error = None

    for attempt in range(1, MAX_ATTEMPTS + 1):
        print(f"[Agent] Attempt {attempt}/{MAX_ATTEMPTS}")

        try:
            diagnosis = diagnose(log_text, repo_path)
            last_diagnosis = diagnosis
            print("[Agent] Diagnosis:", diagnosis)

            fix = generate_fix(diagnosis, repo_path)
            last_fix = fix
            print("[Agent] Suggested Fix:", fix)

            apply_fix(repo_path, fix)

            result = verify_fix(repo_path)

            if result:
                print("[Agent] Fix successful!")
                return {
                    "success": True,
                    "attempts": attempt,
                    "diagnosis": last_diagnosis,
                    "fix": last_fix,
                }

            print("[Agent] Fix failed.")
            if attempt < MAX_ATTEMPTS:
                print("[Agent] Agent will investigate and try again...")
            else:
                print("[Agent] Maximum attempts reached.")

        except Exception as exc:
            last_error = str(exc)
            print(f"[Agent] Agent step failed: {exc}")
            last_diagnosis = last_diagnosis or "AI diagnosis unavailable"
            last_fix = last_fix or {"error": last_error}

            if attempt < MAX_ATTEMPTS:
                print("[Agent] Retrying after external AI failure...")
                continue

            return {
                "success": False,
                "attempts": attempt,
                "diagnosis": last_diagnosis,
                "fix": last_fix,
                "error": last_error,
            }

    final_error = last_error or (
        last_fix.get("error") if isinstance(last_fix, dict) and last_fix.get("error")
        else "Diagnosis and fallback fix generated, but verification tests still failed after all attempts."
    )

    return {
        "success": False,
        "attempts": MAX_ATTEMPTS,
        "diagnosis": last_diagnosis or "AI diagnosis unavailable",
        "fix": last_fix,
        "error": final_error,
    }
