"""Service Commandes - gère le panier et les commandes (POST /orders).

Communication inter-services (HTTP) :
  1. GET  {CATALOGUE_URL}/products/<id>          -> vérifie l'existence et le stock
  2. POST {CATALOGUE_URL}/products/<id>/reserve  -> décrémente le stock
  3. POST {NOTIFICATIONS_URL}/notify             -> email de confirmation (best effort)
Stockage : SQLite local (data/orders.db).
"""
import json
import os
import sqlite3
from datetime import datetime, timezone
from pathlib import Path

import requests
from flask import Flask, jsonify, request

app = Flask(__name__)
app.json.ensure_ascii = False

DB_FILE = Path(os.getenv("DB_FILE", Path(__file__).parent / "data" / "orders.db"))
CATALOGUE_URL = os.getenv("CATALOGUE_URL", "http://catalogue:8000").rstrip("/")
NOTIFICATIONS_URL = os.getenv("NOTIFICATIONS_URL", "http://notifications:8000").rstrip("/")
TIMEOUT = 15


def db():
    DB_FILE.parent.mkdir(parents=True, exist_ok=True)
    con = sqlite3.connect(DB_FILE)
    con.row_factory = sqlite3.Row
    con.execute("""CREATE TABLE IF NOT EXISTS orders (
        id INTEGER PRIMARY KEY AUTOINCREMENT, email TEXT NOT NULL, items TEXT NOT NULL,
        total REAL NOT NULL, status TEXT NOT NULL, notified INTEGER NOT NULL, created_at TEXT NOT NULL)""")
    return con


def row_to_dict(r):
    d = dict(r)
    d["items"] = json.loads(d["items"])
    d["notified"] = bool(d["notified"])
    return d


@app.get("/")
@app.get("/health")
def health():
    return jsonify(status="ok", service="commandes", catalogue_url=CATALOGUE_URL,
                   notifications_url=NOTIFICATIONS_URL,
                   endpoints=["POST /orders", "GET /orders", "GET /orders/<id>"])


@app.post("/orders")
def create_order():
    body = request.get_json(silent=True) or {}
    email = body.get("email")
    items = body.get("items") or ([{"product_id": body["product_id"], "quantity": body.get("quantity", 1)}]
                                  if "product_id" in body else [])
    if not email or not items:
        return jsonify(error="Champs requis : email et items[{product_id, quantity}]"), 400

    # 1) Vérification auprès du service Catalogue
    lines, total = [], 0.0
    for it in items:
        pid, qty = int(it["product_id"]), int(it.get("quantity", 1))
        try:
            r = requests.get(f"{CATALOGUE_URL}/products/{pid}", timeout=TIMEOUT)
        except requests.RequestException as e:
            return jsonify(error="Service Catalogue indisponible", detail=str(e)), 503
        if r.status_code == 404:
            return jsonify(error=f"Produit {pid} introuvable"), 404
        p = r.json()
        if p["stock"] < qty:
            return jsonify(error=f"Stock insuffisant pour '{p['name']}'", stock=p["stock"]), 409
        lines.append({"product_id": pid, "name": p["name"], "quantity": qty, "unit_price": p["price"]})
        total += p["price"] * qty

    # 2) Réservation du stock
    for ln in lines:
        r = requests.post(f"{CATALOGUE_URL}/products/{ln['product_id']}/reserve",
                          json={"quantity": ln["quantity"]}, timeout=TIMEOUT)
        if r.status_code != 200:
            return jsonify(error="Réservation refusée", detail=r.json()), 409

    created = datetime.now(timezone.utc).isoformat(timespec="seconds")
    with db() as con:
        cur = con.execute("INSERT INTO orders(email,items,total,status,notified,created_at) VALUES(?,?,?,?,?,?)",
                          (email, json.dumps(lines, ensure_ascii=False), round(total, 2), "confirmée", 0, created))
        order_id = cur.lastrowid

    # 3) Notification (une panne du service Notifications ne bloque pas la commande)
    notified = False
    try:
        r = requests.post(f"{NOTIFICATIONS_URL}/notify", timeout=TIMEOUT, json={
            "to": email, "subject": f"Confirmation de votre commande #{order_id}",
            "message": f"Merci ! Votre commande #{order_id} d'un montant de {total:.2f} TND est confirmée.",
            "order_id": order_id})
        notified = r.status_code in (200, 201)
    except requests.RequestException:
        pass
    with db() as con:
        con.execute("UPDATE orders SET notified=? WHERE id=?", (int(notified), order_id))
        order = row_to_dict(con.execute("SELECT * FROM orders WHERE id=?", (order_id,)).fetchone())
    return jsonify(order), 201


@app.get("/orders")
def list_orders():
    with db() as con:
        return jsonify([row_to_dict(r) for r in con.execute("SELECT * FROM orders ORDER BY id DESC")])


@app.get("/orders/<int:order_id>")
def get_order(order_id):
    with db() as con:
        r = con.execute("SELECT * FROM orders WHERE id=?", (order_id,)).fetchone()
    return (jsonify(row_to_dict(r)), 200) if r else (jsonify(error="Commande introuvable"), 404)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", 8000)))
