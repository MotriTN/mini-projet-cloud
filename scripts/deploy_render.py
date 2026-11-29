"""Déclenche le déploiement des 3 services Render (créés par render.yaml).

Usage :  RENDER_API_KEY=rnd_xxx python scripts/deploy_render.py
Attend la fin de chaque déploiement et échoue si l'un d'eux échoue.
"""
import os
import sys
import time

import requests

API = "https://api.render.com/v1"
SERVICES = ["motritn-pme-catalogue", "motritn-pme-notifications", "motritn-pme-commandes"]
H = {"Authorization": f"Bearer {os.environ['RENDER_API_KEY']}", "Accept": "application/json"}


def service(name):
    r = requests.get(f"{API}/services", headers=H, params={"name": name, "limit": 1}, timeout=30)
    r.raise_for_status()
    items = r.json()
    if not items:
        sys.exit(f"Service {name} introuvable : appliquez d'abord render.yaml (New > Blueprint).")
    return items[0]["service"]


deploys = {}
for name in SERVICES:
    s = service(name)
    r = requests.post(f"{API}/services/{s['id']}/deploys", headers=H, json={"clearCache": "do_not_clear"}, timeout=30)
    r.raise_for_status()
    deploys[name] = (s["id"], r.json()["id"], s["serviceDetails"]["url"])
    print(f"🚀 {name} : déploiement {deploys[name][1]} lancé")

failed = False
for name, (sid, did, url) in deploys.items():
    for _ in range(90):  # 15 min max
        status = requests.get(f"{API}/services/{sid}/deploys/{did}", headers=H, timeout=30).json()["status"]
        if status in ("live", "build_failed", "update_failed", "canceled", "deactivated"):
            break
        time.sleep(10)
    ok = status == "live"
    failed |= not ok
    print(f"{'✅' if ok else '❌'} {name:26s} {status:14s} {url}")

sys.exit(1 if failed else 0)
