from agent.agent_controller import run_agent


ci_log = """
FAILED test_app.py::test_add

E       assert -1 == 5
E        +  where -1 = add(2, 3)

test_app.py:5: AssertionError
"""


result = run_agent(ci_log, "demo_repo")

print("\n==============================")
print("FINAL RESULT:", result)
print("==============================")