# Mini-projet Cloud — Cloudifier une PME e-business (microservices)

3 microservices Flask conteneurisés :

| Service | Endpoint principal | Port local (compose) |
|---|---|---|
| `catalogue/` | `GET /products` | http://localhost:7861 |
| `commandes/` | `POST /orders` (appelle Catalogue + Notifications) | http://localhost:7862 |
| `notifications/` | `POST /notify` | http://localhost:7863 |

## Lancer en local (Docker Desktop)

```bash
docker compose up --build
```

Test de la communication entre services :

```bash
curl -X POST http://localhost:7862/orders -H "Content-Type: application/json" -d "{\"email\":\"client@example.tn\",\"items\":[{\"product_id\":1,\"quantity\":2}]}"
curl http://localhost:7861/products/1        # le stock est passé de 120 à 118
curl http://localhost:7863/notifications     # l'email de confirmation est enregistré
```

## Tests

```bash
pip install flask requests pytest
cd catalogue && pytest -q && cd ../commandes && pytest -q && cd ../notifications && pytest -q
```

## Déploiement sur Hugging Face Spaces

- **Automatique (CI/CD)** : ajoutez les secrets GitHub `HF_TOKEN` (token Write) et `HF_USERNAME`, puis faites un `git push` sur `main`.
- **Manuel** : `pip install huggingface_hub`, puis lancez `python scripts/deploy_hf.py` en ayant défini `HF_TOKEN` et `HF_USERNAME`.

URLs : `https://<user>-pme-catalogue.hf.space`, `https://<user>-pme-commandes.hf.space`, `https://<user>-pme-notifications.hf.space`.

## Bonus

- **A, Supabase** : exécutez `supabase/schema.sql`, puis ajoutez `SUPABASE_URL` et `SUPABASE_KEY` aux secrets du Space catalogue.
- **B, Docker Compose** : `docker-compose.yml`.
- **C, CI/CD** : `.github/workflows/deploy.yml` (test → build → deploy).

Le rapport complet se trouve dans `docs/rapport.docx` (source : `docs/rapport.md`, schémas dans `docs/img/`).
