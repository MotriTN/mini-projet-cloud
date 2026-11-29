"""Service Catalogue - gère la liste des produits (GET /products).

Stockage : fichier JSON local (data/products.json) par défaut.
Bonus A : si SUPABASE_URL et SUPABASE_KEY sont définies, lit/écrit dans
la table `products` de Supabase (PostgreSQL) via son API REST.
"""
import json
import os
import threading
from pathlib import Path

import requests
from flask import Flask, jsonify, request

app = Flask(__name__)
app.json.ensure_ascii = False

DATA_FILE = Path(os.getenv("DATA_FILE", Path(__file__).parent / "data" / "products.json"))
SUPABASE_URL = os.getenv("SUPABASE_URL", "").rstrip("/")
SUPABASE_KEY = os.getenv("SUPABASE_KEY", "")
_lock = threading.Lock()


def use_supabase():
    return bool(SUPABASE_URL and SUPABASE_KEY)


def _sb_headers():
    return {"apikey": SUPABASE_KEY, "Authorization": f"Bearer {SUPABASE_KEY}",
            "Content-Type": "application/json", "Prefer": "return=representation"}


def load_products():
    if use_supabase():
        r = requests.get(f"{SUPABASE_URL}/rest/v1/products?select=*&order=id", headers=_sb_headers(), timeout=10)
        r.raise_for_status()
        return r.json()
    with _lock:
        return json.loads(DATA_FILE.read_text(encoding="utf-8"))


def save_stock(product_id, new_stock):
    if use_supabase():
        r = requests.patch(f"{SUPABASE_URL}/rest/v1/products?id=eq.{product_id}",
                           headers=_sb_headers(), json={"stock": new_stock}, timeout=10)
        r.raise_for_status()
        return
    with _lock:
        products = json.loads(DATA_FILE.read_text(encoding="utf-8"))
        for p in products:
            if p["id"] == product_id:
                p["stock"] = new_stock
        DATA_FILE.write_text(json.dumps(products, ensure_ascii=False, indent=2), encoding="utf-8")


def find(product_id):
    return next((p for p in load_products() if p["id"] == product_id), None)


@app.get("/")
def home():
    rows = "".join(
        f"<tr><td>{p['id']}</td><td>{p['name']}</td><td>{p['category']}</td>"
        f"<td>{p['price']} TND</td><td>{p['stock']}</td></tr>" for p in load_products())
    return f"""<!doctype html><html lang="fr"><head><meta charset="utf-8">
<title>Catalogue - Artisanat Tunisien</title>
<style>body{{font-family:system-ui;max-width:860px;margin:40px auto;padding:0 16px;color:#222}}
h1{{color:#2e7d32}}table{{width:100%;border-collapse:collapse}}td,th{{padding:8px;border-bottom:1px solid #ddd;text-align:left}}
th{{background:#e8f5e9}}code{{background:#f4f4f4;padding:2px 6px}}</style></head><body>
<h1>🌿 Catalogue - Produits artisanaux</h1>
<p>Microservice <b>Catalogue</b> déployé en conteneur Docker. Source : <b>{'Supabase' if use_supabase() else 'JSON'}</b></p>
<table><tr><th>ID</th><th>Produit</th><th>Catégorie</th><th>Prix</th><th>Stock</th></tr>{rows}</table>
<p>API : <code>GET /products</code> · <code>GET /products/&lt;id&gt;</code> · <code>GET /health</code></p></body></html>"""


@app.get("/health")
def health():
    return jsonify(status="ok", service="catalogue", storage="supabase" if use_supabase() else "json")


@app.get("/products")
def list_products():
    return jsonify(load_products())


@app.get("/products/<int:product_id>")
def get_product(product_id):
    p = find(product_id)
    return (jsonify(p), 200) if p else (jsonify(error="Produit introuvable"), 404)


@app.post("/products/<int:product_id>/reserve")
def reserve(product_id):
    """Décrémente le stock (appelé par le service Commandes)."""
    qty = int((request.get_json(silent=True) or {}).get("quantity", 1))
    p = find(product_id)
    if not p:
        return jsonify(error="Produit introuvable"), 404
    if qty < 1 or p["stock"] < qty:
        return jsonify(error="Stock insuffisant", stock=p["stock"]), 409
    save_stock(product_id, p["stock"] - qty)
    return jsonify(product_id=product_id, reserved=qty, stock=p["stock"] - qty)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", 7860)))
