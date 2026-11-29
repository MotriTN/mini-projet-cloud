"""Service Notifications - envoie les emails de confirmation (POST /notify).

Par défaut, l'email est simulé et journalisé dans data/notifications.json
(les Spaces gratuits bloquent le SMTP). Si RESEND_API_KEY est définie,
l'email est réellement envoyé via l'API HTTP de Resend (offre gratuite).
"""
import json
import os
import threading
from datetime import datetime, timezone
from pathlib import Path

import requests
from flask import Flask, jsonify, request

app = Flask(__name__)
app.json.ensure_ascii = False

DATA_FILE = Path(os.getenv("DATA_FILE", Path(__file__).parent / "data" / "notifications.json"))
RESEND_API_KEY = os.getenv("RESEND_API_KEY", "")
MAIL_FROM = os.getenv("MAIL_FROM", "Boutique Artisanale <onboarding@resend.dev>")
_lock = threading.Lock()


def load():
    if not DATA_FILE.exists():
        return []
    return json.loads(DATA_FILE.read_text(encoding="utf-8"))


def send_email(to, subject, message):
    if not RESEND_API_KEY:
        return "simulé"
    r = requests.post("https://api.resend.com/emails", timeout=10,
                      headers={"Authorization": f"Bearer {RESEND_API_KEY}"},
                      json={"from": MAIL_FROM, "to": [to], "subject": subject, "text": message})
    return "envoyé" if r.ok else f"échec ({r.status_code})"


@app.get("/")
@app.get("/health")
def health():
    return jsonify(status="ok", service="notifications", mode="resend" if RESEND_API_KEY else "simulation",
                   endpoints=["POST /notify", "GET /notifications"])


@app.post("/notify")
def notify():
    body = request.get_json(silent=True) or {}
    to, subject, message = body.get("to"), body.get("subject", "Notification"), body.get("message", "")
    if not to:
        return jsonify(error="Champ requis : to"), 400
    status = send_email(to, subject, message)
    with _lock:
        items = load()
        entry = {"id": len(items) + 1, "to": to, "subject": subject, "message": message,
                 "order_id": body.get("order_id"), "status": status,
                 "sent_at": datetime.now(timezone.utc).isoformat(timespec="seconds")}
        items.append(entry)
        DATA_FILE.parent.mkdir(parents=True, exist_ok=True)
        DATA_FILE.write_text(json.dumps(items, ensure_ascii=False, indent=2), encoding="utf-8")
    app.logger.warning("EMAIL -> %s | %s | %s", to, subject, status)
    return jsonify(entry), 201


@app.get("/notifications")
def list_notifications():
    return jsonify(list(reversed(load())))


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", 7860)))
