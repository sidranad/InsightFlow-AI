from diagnoser import diagnose_failure


def main():
    repo_path = "."

    sample_log = """
Running pytest...

Installing dependencies...

============================= test session starts =============================

collected 5 items

tests/test_app.py::test_app FAILED

=================================== FAILURES ===================================

______________________________ test_app ______________________________

E   ModuleNotFoundError: No module named 'requests'

=========================== short test summary info ===========================
FAILED tests/test_app.py::test_app
============================== 1 failed in 0.42s ===============================

Process completed with exit code 1
"""

    result = diagnose_failure(sample_log, repo_path)

    print("\n================ DIAGNOSIS ================\n")
    print(result["diagnosis"])

    print("\n============= REPOSITORY MATCHES =============\n")
    for match in result["repository_matches"]:
        print(match)


if __name__ == "__main__":
    main()