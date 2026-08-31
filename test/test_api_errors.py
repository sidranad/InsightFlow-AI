from backend.app import app


def test_analyze_handles_backend_exception(monkeypatch):
    def boom(*args, **kwargs):
        raise RuntimeError("Gemini quota exceeded")

    monkeypatch.setattr("backend.routes.run_agent", boom)

    client = app.test_client()
    response = client.post("/api/analyze", json={"ci_log": "boom"})

    assert response.status_code == 503
    payload = response.get_json()
    assert payload["success"] is False
    assert "Gemini quota exceeded" in payload["error"]
