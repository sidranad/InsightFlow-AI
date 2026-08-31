#!/usr/bin/env python
import sys
sys.path.insert(0, '.')

from pathlib import Path
import json
from google import genai
import os
from dotenv import load_dotenv

load_dotenv()
api_key = os.getenv('GEMINI_API_KEY')
client = genai.Client(api_key=api_key)

prompt = 'Return only {"file": ".venv/Lib/site-packages/_pytest/__init__.py", "action": "replace", "old_text": "return int(a) + int(b)", "new_text": "return int(a) + int(b)"}'

print("Calling API...")
interaction = client.interactions.create(
    model='gemini-3.6-flash',
    input=prompt
)
response_text = interaction.output_text.strip()
print('API response:', response_text[:300])

try:
    fix = json.loads(response_text)
    print('\nParsed fix:')
    print(json.dumps(fix, indent=2))
    
    # Check validations
    repo_path = '.'
    repo = Path(repo_path).resolve()
    fix_file = fix.get("file", "").replace("\\", "/").lstrip("./")
    target = (repo / fix_file).resolve()

    target_str = str(target).lower()
    
    print(f'\nValidation checks:')
    print(f'  old_text: {repr(fix.get("old_text")[:30])}...')
    print(f'  new_text: {repr(fix.get("new_text")[:30])}...')
    print(f'  old == new: {fix.get("old_text") == fix.get("new_text")}')
    print(f'  target: {target}')
    print(f'  venv in target: {"venv" in target_str}')
    print(f'  site-packages in target: {"site-packages" in target_str}')
    
    should_fallback = (
        not fix.get("old_text") or not fix.get("new_text") or 
        fix.get("old_text") == fix.get("new_text") or
        "venv" in target_str or ".git" in target_str or "site-packages" in target_str
    )
    
    print(f'\nShould use fallback: {should_fallback}')
    
except Exception as e:
    print(f'Error: {e}')
    import traceback
    traceback.print_exc()
