"""Service Catalogue - gère la liste des produits (GET /products).

Persistance :
  - par défaut : fichier JSON local (data/products.json) -> Partie 3 (conteneur seul)
  - si DATABASE_URL est définie : PostgreSQL (conteneur `db`) -> Bonus 1
"""
import json
import os
import threading
from pathlib import Path

from flask import Flask, jsonify, request

app = Flask(__name__)
app.json.ensure_ascii = False

DATA_FILE = Path(os.getenv("DATA_FILE", Path(__file__).parent / "data" / "products.json"))
DATABASE_URL = os.getenv("DATABASE_URL", "")
_lock = threading.Lock()
COLS = ("id", "name", "category", "price", "stock")


def use_db():
    return bool(DATABASE_URL)


def _conn():
    import psycopg  # importé seulement si PostgreSQL est utilisé
    return psycopg.connect(DATABASE_URL, connect_timeout=5)


def _row(r):
    d = dict(zip(COLS, r))
    d["price"] = float(d["price"])
    return d


def load_products():
    if use_db():
        with _conn() as c:
            return [_row(r) for r in c.execute("SELECT id,name,category,price,stock FROM products ORDER BY id")]
    with _lock:
        return json.loads(DATA_FILE.read_text(encoding="utf-8"))


def find(product_id):
    if use_db():
        with _conn() as c:
            r = c.execute("SELECT id,name,category,price,stock FROM products WHERE id=%s", (product_id,)).fetchone()
            return _row(r) if r else None
    return next((p for p in load_products() if p["id"] == product_id), None)


def reserve_stock(product_id, qty):
    """Décrémente le stock de façon atomique. Retourne le nouveau stock, ou None si insuffisant."""
    if use_db():
        with _conn() as c:
            r = c.execute("UPDATE products SET stock = stock - %s WHERE id=%s AND stock >= %s RETURNING stock",
                          (qty, product_id, qty)).fetchone()
            return r[0] if r else None
    with _lock:
        products = json.loads(DATA_FILE.read_text(encoding="utf-8"))
        for p in products:
            if p["id"] == product_id:
                if p["stock"] < qty:
                    return None
                p["stock"] -= qty
                DATA_FILE.write_text(json.dumps(products, ensure_ascii=False, indent=2), encoding="utf-8")
                return p["stock"]
    return None


@app.get("/")
def home():
    rows = "".join(
        f"<tr><td>{p['id']}</td><td>{p['name']}</td><td>{p['category']}</td>"
        f"<td>{p['price']:.2f} TND</td><td>{p['stock']}</td></tr>" for p in load_products())
    return f"""<!doctype html><html lang="fr"><head><meta charset="utf-8">
<title>Catalogue - Artisanat Tunisien</title>
<style>body{{font-family:system-ui;max-width:860px;margin:40px auto;padding:0 16px;color:#222}}
h1{{color:#2e7d32}}table{{width:100%;border-collapse:collapse}}td,th{{padding:8px;border-bottom:1px solid #ddd;text-align:left}}
th{{background:#e8f5e9}}code{{background:#f4f4f4;padding:2px 6px}}</style></head><body>
<h1>🌿 Catalogue - Produits artisanaux</h1>
<p>Microservice <b>Catalogue</b> conteneurisé avec Docker. Persistance : <b>{'PostgreSQL' if use_db() else 'fichier JSON'}</b></p>
<table><tr><th>ID</th><th>Produit</th><th>Catégorie</th><th>Prix</th><th>Stock</th></tr>{rows}</table>
<p>API : <code>GET /products</code> · <code>GET /products/&lt;id&gt;</code> · <code>GET /health</code></p></body></html>"""


@app.get("/health")
def health():
    return jsonify(status="ok", service="catalogue", storage="postgresql" if use_db() else "json")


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
    new_stock = reserve_stock(product_id, qty) if qty >= 1 else None
    if new_stock is None:
        return jsonify(error="Stock insuffisant", stock=p["stock"]), 409
    return jsonify(product_id=product_id, reserved=qty, stock=new_stock)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", 8000)))
