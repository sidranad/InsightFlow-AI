from pathlib import Path

content = Path('backend/fixer.py').read_text()

# Find and replace the _candidate_fix_file function
new_function = '''def _candidate_fix_file(repo):
    candidates = []

    for name in ("app.py", "main.py"):
        path = repo / name
        path_str = str(path).lower()
        if path.exists() and "venv" not in path_str:
            candidates.append(path)

    for path in sorted(repo.rglob("*.py")):
        path_str = str(path).lower()
        if path not in candidates and path.is_file() and "venv" not in path_str and ".git" not in path_str:
            candidates.append(path)

    for path in candidates:
        try:
            if path.read_text(encoding="utf-8").strip():
                return path
        except Exception:
            continue

    return repo / "main.py"'''

# Find the start and end of the function
start_idx = content.find('def _candidate_fix_file(repo):')
end_idx = content.find('\n\ndef _fallback_fix(', start_idx)

if start_idx >= 0 and end_idx >= 0:
    new_content = content[:start_idx] + new_function + content[end_idx:]
    Path('backend/fixer.py').write_text(new_content)
    print("Updated _candidate_fix_file function")
else:
    print("Could not find function bounds")
    print(f"start_idx={start_idx}, end_idx={end_idx}")
