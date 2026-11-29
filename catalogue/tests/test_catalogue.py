import json
import shutil
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import app as catalogue  # noqa: E402


@pytest.fixture
def client(tmp_path, monkeypatch):
    f = tmp_path / "products.json"
    shutil.copy(Path(catalogue.__file__).parent / "data" / "products.json", f)
    monkeypatch.setattr(catalogue, "DATA_FILE", f)
    monkeypatch.setattr(catalogue, "SUPABASE_URL", "")
    return catalogue.app.test_client()


def test_list_products(client):
    r = client.get("/products")
    assert r.status_code == 200 and len(r.get_json()) == 6


def test_get_product_and_404(client):
    assert client.get("/products/1").get_json()["name"].startswith("Savon")
    assert client.get("/products/999").status_code == 404


def test_reserve_decrements_stock(client):
    r = client.post("/products/2/reserve", json={"quantity": 5})
    assert r.status_code == 200 and r.get_json()["stock"] == 40
    assert client.get("/products/2").get_json()["stock"] == 40


def test_reserve_out_of_stock(client):
    assert client.post("/products/6/reserve", json={"quantity": 1}).status_code == 409


def test_home_html(client):
    assert "Catalogue" in client.get("/").get_data(as_text=True)
