from fixer import generate_fix


def main():
    diagnosis = """
ROOT CAUSE:
The project is using the requests package, but requests is missing
from requirements.txt.

WHY IT HAPPENED:
backend/app.py imports requests, but the dependency is not declared
in requirements.txt.

EVIDENCE:
backend/app.py imports requests.

FILE TO CHANGE:
requirements.txt

SUGGESTED FIX:
Add requests to requirements.txt.
"""

    result = generate_fix(diagnosis, ".")

    print("\n================ GENERATED FIX ================\n")
    print("File:", result["file"])
    print("Action:", result["action"])
    print("Old text:", repr(result["old_text"]))
    print("New text:", repr(result["new_text"]))
    print("Reason:", result["reason"])


if __name__ == "__main__":
    main()