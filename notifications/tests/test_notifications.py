import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import app as notifications  # noqa: E402


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setattr(notifications, "DATA_FILE", tmp_path / "n.json")
    monkeypatch.setattr(notifications, "RESEND_API_KEY", "")
    return notifications.app.test_client()


def test_notify_and_list(client):
    r = client.post("/notify", json={"to": "a@b.tn", "subject": "Test", "message": "Bonjour"})
    assert r.status_code == 201 and r.get_json()["status"] == "simulé"
    assert client.get("/notifications").get_json()[0]["to"] == "a@b.tn"


def test_notify_requires_recipient(client):
    assert client.post("/notify", json={}).status_code == 400
