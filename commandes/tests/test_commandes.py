import sys
from pathlib import Path
from unittest.mock import MagicMock

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import app as commandes  # noqa: E402

PRODUCTS = {1: {"id": 1, "name": "Savon", "price": 8.5, "stock": 10},
            6: {"id": 6, "name": "Néroli", "price": 48.0, "stock": 0}}


def resp(code, data):
    m = MagicMock(status_code=code)
    m.json.return_value = data
    return m


def fake_get(url, timeout):
    pid = int(url.rsplit("/", 1)[1])
    return resp(200, PRODUCTS[pid]) if pid in PRODUCTS else resp(404, {"error": "x"})


def fake_post(url, json, timeout):
    return resp(201 if url.endswith("/notify") else 200, {"ok": True})


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setattr(commandes, "DB_FILE", tmp_path / "orders.db")
    monkeypatch.setattr(commandes.requests, "get", fake_get)
    monkeypatch.setattr(commandes.requests, "post", fake_post)
    return commandes.app.test_client()


def test_create_order_calls_catalogue_and_notifies(client):
    r = client.post("/orders", json={"email": "a@b.tn", "items": [{"product_id": 1, "quantity": 2}]})
    assert r.status_code == 201
    o = r.get_json()
    assert o["total"] == 17.0 and o["notified"] is True and o["status"] == "confirmée"
    assert len(client.get("/orders").get_json()) == 1


def test_out_of_stock(client):
    r = client.post("/orders", json={"email": "a@b.tn", "product_id": 6, "quantity": 1})
    assert r.status_code == 409


def test_unknown_product(client):
    assert client.post("/orders", json={"email": "a@b.tn", "product_id": 99}).status_code == 404


def test_validation(client):
    assert client.post("/orders", json={}).status_code == 400
