import json, urllib.request
payload = {
    'ci_log': 'Traceback (most recent call last):\n  File "app.py", line 3, in <module>\n    print(a + b)\nTypeError: unsupported operand type(s) for +: \'int\' and \'str\''
}
req = urllib.request.Request(
    'http://127.0.0.1:5000/api/analyze',
    data=json.dumps(payload).encode(),
    headers={'Content-Type': 'application/json'},
    method='POST'
)
with urllib.request.urlopen(req, timeout=30) as r:
    print('status', r.status)
    print(r.read().decode())
