<p align="center">
  <img src="docs/img/banner.png" alt="Cloudifier une PME tunisienne de cosmétiques artisanaux" width="100%">
</p>

<p align="center">
  <a href="https://github.com/MotriTN/mini-projet-cloud/actions/workflows/ci.yml"><img src="https://github.com/MotriTN/mini-projet-cloud/actions/workflows/ci.yml/badge.svg" alt="CI microservices"></a>
  <img src="https://img.shields.io/badge/Docker-Compose-2496ED?logo=docker&logoColor=white" alt="Docker Compose">
  <img src="https://img.shields.io/badge/Flask-3%20microservices-2F4A26?logo=flask&logoColor=white" alt="Flask">
  <img src="https://img.shields.io/badge/PostgreSQL-16-336791?logo=postgresql&logoColor=white" alt="PostgreSQL">
  <img src="https://img.shields.io/badge/tests-11%20r%C3%A9ussis-6B7F3A" alt="11 tests">
</p>

<p align="center">
  <b>Mini-projet Cloud Computing · 3<sup>e</sup> année E-business</b><br>
  TRIGUI Mohamed · Enseignant : M. Kais LOUKIL · Novembre 2026
</p>

<p align="center">
  📄 <a href="docs/rapport.pdf"><b>Rapport (PDF)</b></a> &nbsp;·&nbsp;
  🌐 <a href="https://claude.ai/artifact/PkRfMPckbNf1h2jzo64qGG"><b>Page de présentation interactive</b></a> &nbsp;·&nbsp;
  🧩 <a href="docs/presentation/index.html">Source de la page</a>
</p>

---

## Le projet en 30 secondes

> **Le problème.** Une PME tunisienne qui vend en ligne des savons à l'huile d'olive, des huiles essentielles et du ghassoul repose sur un seul serveur physique : le site plante pendant les pics du Ramadan, des données ont été perdues, les newsletters partent à la main et rien ne surveille le site.
>
> **La solution.** Migrer vers le **Cloud public** et découper l'application en **microservices conteneurisés**. Ce dépôt en est le prototype : 3 services Flask + PostgreSQL, orchestrés par Docker Compose et testés par GitHub Actions.

| Problème de la PME | Remède Cloud | Ce que le prototype démontre |
|---|---|---|
| Le site plante lors des pics | Élasticité du Cloud public | Services indépendants en conteneurs, prêts pour un service de conteneurs managé |
| Perte de données | Base managée (DBaaS) sauvegardée | PostgreSQL sur volume persistant : les données survivent à `down` / `up` |
| Newsletters manuelles | SaaS d'emailing | Le service Notifications envoie l'email de confirmation de chaque commande |
| Aucune supervision | Supervision SaaS | `/health` sur chaque service + healthchecks Docker |

## Architecture

<p align="center"><img src="docs/img/microservices.png" alt="Architecture microservices" width="85%"></p>

| Service | Rôle | Endpoints | Persistance | Port |
|---|---|---|---|---|
| **catalogue/** | Produits et stock | `GET /products`, `GET /products/{id}`, `POST /products/{id}/reserve`, `GET /health` | PostgreSQL (`db`) | 8000 |
| **commandes/** | Commandes | `POST /orders`, `GET /orders`, `GET /orders/{id}`, `GET /health` | SQLite, volume `orders-data` | 8001 |
| **notifications/** | Emails de confirmation | `POST /notify`, `GET /notifications`, `GET /health` | JSON, volume `notifications-data` | 8002 |
| **db** | Base du Catalogue | port 5432 interne | volume `pgdata` | non exposé |

**Parcours d'une commande :** `POST /orders` → vérification du stock auprès du Catalogue → réservation atomique dans PostgreSQL (stock **120 → 118**) → enregistrement SQLite → email via Notifications → **201** avec `notified: true`.

<p align="center"><img src="docs/img/presentation-architecture.png" alt="Schéma interactif de la page de présentation" width="85%"><br>
<sub>Schéma interactif : <a href="https://claude.ai/artifact/PkRfMPckbNf1h2jzo64qGG">ouvrir la page de présentation</a> pour cliquer sur les services et rejouer une commande.</sub></p>

## Démarrage rapide

```bash
git clone https://github.com/MotriTN/mini-projet-cloud.git
cd mini-projet-cloud
docker compose up -d --build
docker ps                      # 4 conteneurs « healthy »
```

Tester la communication entre services :

```bash
curl -X POST http://localhost:8001/orders -H "Content-Type: application/json" \
  -d '{"email":"client@example.tn","items":[{"product_id":1,"quantity":2}]}'
curl http://localhost:8000/products/1        # stock : 120 → 118
curl http://localhost:8002/notifications     # email de confirmation enregistré
curl http://localhost:8000/health            # "storage": "postgresql"
docker compose exec db psql -U pme -d catalogue -c "SELECT id,name,stock FROM products;"
```

Arrêt : `docker compose down` (les données sont conservées). Réinitialisation complète : `docker compose down -v`.

<details>
<summary><b>Partie 3 : lancer le Catalogue seul</b></summary>

```bash
cd catalogue
docker build -t mon-app .
docker run -p 8000:8000 mon-app      # http://localhost:8000
```
</details>

## Résilience

| Situation | Réponse |
|---|---|
| Commande normale | **201**, `notified: true` |
| Produit en rupture (néroli, stock 0) | **409** Stock insuffisant |
| Produit inconnu | **404** |
| Requête incomplète | **400** |
| Catalogue arrêté | **503** Service Catalogue indisponible |
| Notifications arrêté | **201**, commande enregistrée avec `notified: false` |

## Bonus

- **Bonus 1 · PostgreSQL conteneurisé** : service `db` (`postgres:16-alpine`) initialisé par `db/init.sql`.
- **Bonus 2 · Compose avancé** : volumes `pgdata`, `orders-data`, `notifications-data` ; réseaux `frontend` / `backend` (la base n'est pas exposée) ; variables via `.env.example` ; healthchecks et `depends_on: service_healthy`.
- **Bonus 3 · CI GitHub Actions** : `.github/workflows/ci.yml` lance 3 jobs de tests pytest, puis construit les images, démarre la pile et passe une vraie commande (test d'intégration).

## Tests

```bash
pip install -r catalogue/requirements.txt pytest
cd catalogue && pytest -q && cd ../commandes && pytest -q && cd ../notifications && pytest -q
```

11 tests unitaires : 5 Catalogue, 4 Commandes, 2 Notifications.

## Le rapport

<p align="center"><a href="docs/rapport.pdf"><img src="docs/img/rapport-apercu.png" alt="Aperçu du rapport : couverture, synthèse, matrice de conformité" width="85%"></a></p>

[`docs/rapport.pdf`](docs/rapport.pdf) : diagnostic, choix du Cloud public, modèles de service, Docker, microservices, bonus, matrice de conformité et scénarios de test. Source : [`docs/rapport.md`](docs/rapport.md) ; reconstruction : `python docs/build/build_pdf.py`.

## Structure du dépôt

```
catalogue/  commandes/  notifications/   3 microservices (app.py, Dockerfile, tests/)
db/init.sql                              schéma et données PostgreSQL
docker-compose.yml                       orchestration (réseaux, volumes, healthchecks)
.github/workflows/ci.yml                 CI GitHub Actions
docs/                                    rapport, captures, schémas, page de présentation
annexe-cloud/                            déploiement Render réalisé avant la mise à jour du sujet
```
