from agent.agent_controller import run_agent
sample = 'Traceback (most recent call last):\n  File "app.py", line 3, in <module>\n    print(a + b)\nTypeError: unsupported operand type(s) for +: \'int\' and \'str\''
print(run_agent(sample, 'demo_repo'))
