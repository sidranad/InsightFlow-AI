from pathlib import Path

from flask import Blueprint, jsonify, request
from agent.agent_controller import run_agent


api = Blueprint("api", __name__)

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DEMO_REPO_PATH = PROJECT_ROOT / "demo_repo"


def _reset_demo_repo(repo_path: Path) -> Path:
    repo = Path(repo_path)
    if repo.exists() and repo.name == "demo_repo":
        broken_code = "def add(a, b):\n    return a - b\n"
        (repo / "app.py").write_text(broken_code, encoding="utf-8")
        (repo / "main.py").write_text(broken_code, encoding="utf-8")
    return repo


@api.route("/health")
def health():
    return jsonify({
        "status": "ok",
        "message": "InsightFlow-AI backend is healthy"
    })


@api.route("/analyze", methods=["POST"])
def analyze():
    data = request.get_json(silent=True) or {}

    ci_log = data.get("ci_log")

    if not ci_log:
        return jsonify({
            "success": False,
            "error": "ci_log is required"
        }), 400

    try:
        repo_path = _reset_demo_repo(DEMO_REPO_PATH)
        result = run_agent(ci_log, str(repo_path))
        return jsonify(result)
    except Exception as exc:
        return jsonify({
            "success": False,
            "attempts": 0,
            "diagnosis": "AI diagnosis unavailable",
            "fix": None,
            "error": str(exc)
        }), 503
