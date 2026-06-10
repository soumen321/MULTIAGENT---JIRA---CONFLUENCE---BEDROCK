from fastapi.testclient import TestClient

from jira_confluence_agent.api.app import app


def test_health():
    client = TestClient(app)
    assert client.get("/health").json()["status"] == "ok"
