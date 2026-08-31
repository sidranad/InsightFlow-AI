# InsightFlow-AI

## AI-Powered CI Failure Diagnosis & Self-Correction Agent

InsightFlow-AI is an **agentic developer tool** that analyzes CI failure logs, identifies the root cause, generates a structured fix, applies the fix to the repository, and verifies the result using automated tests.

Instead of manually reading long and confusing CI logs, developers can provide a failure log and let the agent investigate and repair the problem.

---

## How It Works

```text
        CI Failure Log
              ↓
          Diagnose
              ↓
        Generate Fix
              ↓
          Apply Fix
              ↓
        Run Verification
              ↓
        ┌──── SUCCESS ────┐
        │                 │
        ↓                 │
      FAIL                │
        ↓                 │
   Investigate            │
        ↓                 │
      Retry ──────────────┘

       Maximum 3 Attempts
```

The agent follows a complete **Diagnose → Fix → Test → Retry** workflow.

---

## Key Features

* CI failure log analysis
* AI-powered root-cause diagnosis
* Structured code-fix generation
* Automatic fix application
* Automated verification with pytest
* Self-correction and retry loop
* Maximum 3 attempts to prevent infinite loops
* Safe repository/file validation
* Gemini API integration
* Fallback mode when the external AI service is unavailable
* Flask REST API
* Simple browser-based frontend

---

## Agent Workflow

### 1. Diagnose

The agent receives a CI failure log and determines:

* Root cause
* Why the failure happened
* Evidence from the log
* File that needs to be changed
* Suggested solution

### 2. Generate Fix

The fixer generates a structured change:

```json
{
  "file": "app.py",
  "action": "replace",
  "old_text": "return a - b",
  "new_text": "return a + b",
  "reason": "Correct the arithmetic implementation."
}
```

### 3. Apply Fix

The agent applies the generated change to the target repository.

### 4. Verify

The verification step runs the project's tests.

### 5. Self-Correction

If the fix fails, the agent can investigate and try again.

The maximum number of attempts is **3**.

---

## Demo Scenario

InsightFlow-AI includes a small `demo_repo` containing an intentionally broken function.

### Initial code

```python
def add(a, b):
    return a - b
```

For the test case:

```text
add(2, 3)
```

the function returns:

```text
-1
```

while the expected result is:

```text
5
```

The CI failure therefore contains:

```text
AssertionError: -1 == 5
```

### Agent Diagnosis

The agent identifies that the implementation is performing the wrong arithmetic operation.

### Generated Fix

```text
return a - b
        ↓
return a + b
```

### Verification

The agent applies the fix and runs the tests.

Example successful output:

```text
[Agent] Attempt 1/3
[Agent] Suggested Fix:
'return a - b' → 'return a + b'

[Agent] Fix successful!

success: True
attempts: 1
```

This demonstrates that InsightFlow-AI does not only **suggest** a solution — it **applies and verifies** the repair.

---

## Test Results

The project test suite currently passes:

```text
8 passed
```

The agent demonstration also successfully completes the repair:

```text
Attempt 1/3
Fix successful!
success: True
attempts: 1
```

---

## Frontend

The project includes a lightweight HTML/JavaScript frontend.

Users can:

1. Paste a CI failure log
2. Click **Analyze Failure**
3. View the diagnosis
4. View the generated fix
5. See the verification result

Frontend:

```text
frontend/index.html
```

---

## API

The Flask backend exposes the following endpoints.

### Health Check

```text
GET /api/health
```

### Analyze CI Failure

```text
POST /api/analyze
```

Request:

```json
{
  "ci_log": "your CI failure log here"
}
```

The API returns the agent's diagnosis, generated fix, attempt count, and verification status.

---

## Tech Stack

* **Python**
* **Flask**
* **Google Gemini API**
* **Pytest**
* **HTML**
* **JavaScript**
* **Git / GitHub**

---

## Project Structure

```text
InsightFlow-AI/
├── agent/
│   └── agent_controller.py
│
├── backend/
│   ├── tools/
│   │   └── repo_tools.py
│   ├── analyzer.py
│   ├── app.py
│   ├── config.py
│   ├── diagnoser.py
│   ├── fix_applier.py
│   ├── fixer.py
│   ├── git_tools.py
│   ├── routes.py
│   └── verifier.py
│
├── data/
│
├── demo_repo/
│   ├── app.py
│   ├── main.py
│   ├── requirements.txt
│   └── test_app.py
│
├── docs/
│   └── agent_architecture.md
│
├── frontend/
│   └── index.html
│
├── test/
│   ├── test_api_errors.py
│   ├── test_app.py
│   └── test_fallback.py
│
├── fix_candidate.py
├── pytest.ini
├── requirements.txt
├── test_agent.py
└── test_fixer_trace.py
```

---

## Installation

Clone the repository:

```bash
git clone https://github.com/sidranad/InsightFlow-AI.git
cd InsightFlow-AI
```

Create and activate the virtual environment:

### Windows

```powershell
python -m venv .venv
.venv\Scripts\activate
```

Install dependencies:

```powershell
pip install -r requirements.txt
```

---

## Gemini API Configuration

Create a `.env` file in the project root:

```text
GEMINI_API_KEY=your_api_key_here
```

The API key should **never be committed to GitHub**.

---

## Running the Backend

Activate the virtual environment:

```powershell
.venv\Scripts\activate
```

Run:

```powershell
python backend/app.py
```

The Flask backend will start locally.

---

## Running the Demo

Open:

```text
frontend/index.html
```

Paste a CI failure log and click:

```text
Analyze Failure
```

The frontend sends the log to the Flask API and displays the diagnosis and generated repair.

---

## Running Tests

Run the complete test suite:

```powershell
python -m pytest
```

Run the agent demonstration:

```powershell
python test_agent.py
```

---

## Self-Correction

InsightFlow-AI implements an agent retry loop:

```text
Attempt 1
   ↓
Diagnose → Fix → Verify
   ↓
 FAIL?
   ↓
Attempt 2
   ↓
Diagnose → Fix → Verify
   ↓
 FAIL?
   ↓
Attempt 3
   ↓
Final Result
```

The system stops after **3 attempts**, preventing an infinite repair loop.

---

## Reliability & Safety

The repair pipeline includes safeguards such as:

* Repository path validation
* Prevention of paths outside the target repository
* Protection against modifying virtual-environment files
* Validation that target files exist
* Validation of generated fix content
* External AI failure handling
* Fallback repair logic
* Maximum retry limit

---

## Hackathon

Built for the **Frontier Engineering Challenge 2026**.

### Core Idea

Most CI failures produce logs that are difficult and time-consuming to understand.

InsightFlow-AI turns that process into an agentic workflow:

```text
Messy CI Log
     ↓
Understand Failure
     ↓
Find Root Cause
     ↓
Generate Repair
     ↓
Apply Repair
     ↓
Run Tests
     ↓
Confirm Success
```

The goal is to move from **"AI tells me what is wrong"** to:

> **"AI investigates, repairs, and verifies the failure."**
