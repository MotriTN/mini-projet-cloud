# Mini-projet Cloud — Cloudifier une PME e-business (microservices)

3 microservices Flask + PostgreSQL, conteneurisés avec Docker et orchestrés par Docker Compose.

| Service | Endpoint principal | URL locale |
|---|---|---|
| `catalogue/` | `GET /products` | http://localhost:8000 |
| `commandes/` | `POST /orders` (appelle Catalogue + Notifications) | http://localhost:8001 |
| `notifications/` | `POST /notify` | http://localhost:8002 |
| `db` | PostgreSQL 16 (interne, non exposé) | — |

## Partie 3 : un conteneur seul

```bash
cd catalogue
docker build -t mon-app .
docker run -p 8000:8000 mon-app      # http://localhost:8000
```

## Partie 4 : toute l'architecture

```bash
docker compose up -d --build
docker ps
```

Test de la communication entre services (Postman ou curl) :

```bash
curl -X POST http://localhost:8001/orders -H "Content-Type: application/json" -d "{\"email\":\"client@example.tn\",\"items\":[{\"product_id\":1,\"quantity\":2}]}"
curl http://localhost:8000/products/1        # le stock est passé de 120 à 118
curl http://localhost:8002/notifications     # l'email de confirmation est enregistré
docker compose exec db psql -U pme -d catalogue -c "SELECT id,name,stock FROM products;"
```

Arrêt : `docker compose down`. Pour tout réinitialiser, y compris les données : `docker compose down -v`.

## Bonus
- **1, PostgreSQL** : service `db` + `db/init.sql`.
- **2, Compose avancé** : volumes `pgdata`, `orders-data` et `notifications-data` ; réseaux `frontend` et `backend` ; variables (`.env.example`) ; healthchecks.
- **3, CI** : `.github/workflows/ci.yml` (tests pytest, build des images, test d'intégration avec Compose).

## Tests unitaires

```bash
pip install -r catalogue/requirements.txt pytest
cd catalogue && pytest -q && cd ../commandes && pytest -q && cd ../notifications && pytest -q
```

Le rapport se trouve dans `docs/rapport.pdf` (source : `docs/rapport.md`, schémas dans `docs/img/`).
