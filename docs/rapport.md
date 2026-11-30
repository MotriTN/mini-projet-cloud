---
title: "Cloudifier une PME e-business avec une architecture microservices"
subtitle: "Mini-projet Cloud Computing — 3ème année E-business — Enseignant : M. Kais LOUKIL"
author: "TRIGUI Mohamed"
date: "Novembre 2026"
lang: fr
---

# Introduction

Une PME tunisienne de vente en ligne de produits artisanaux (cosmétiques naturels, huiles essentielles, savons) souhaite moderniser son infrastructure. En tant que consultants juniors en transformation digitale, nous proposons une migration vers le Cloud fondée sur une architecture microservices, et nous la démontrons par un prototype fonctionnel de microservices conteneurisés, exécuté avec Docker Desktop et orchestré par Docker Compose. Le code est versionné sur GitHub et la CI est assurée par GitHub Actions.

Ce dossier comprend : (1) le diagnostic et la stratégie Cloud, (2) la mise en place de l'environnement Docker, (3) le développement d'une application conteneurisée, (4) l'architecture microservices orchestrée par Docker Compose, ainsi que les trois activités bonus. En annexe, nous présentons aussi le déploiement Cloud réel réalisé avant la mise à jour du sujet (VM GitHub Codespaces et plateforme Render).

# Synthèse {#synthese .synthese}

::: {.problem}
**Le problème.** Le site de la PME repose sur un serveur physique unique : il plante lors des pics de trafic (Ramadan, fêtes), une panne a déjà fait perdre des données, les newsletters sont envoyées à la main et aucune supervision n'alerte l'équipe en cas d'incident.
:::

::: {.reco}
**Notre recommandation : le Cloud public.** Il apporte l'élasticité pour les pics, des bases managées sauvegardées automatiquement, des SaaS pour les newsletters et l'analyse client, et un modèle OPEX adapté au budget d'une PME de 2 développeurs, sans administrateur système.
:::

**Ce que nous avons construit.** Un prototype de l'architecture cible : trois microservices Flask (Catalogue, Commandes, Notifications), chacun avec son Dockerfile, son API REST et sa propre persistance, plus une base PostgreSQL. Le tout est orchestré par Docker Compose (réseaux `frontend` / `backend`, volumes persistants, variables d'environnement, healthchecks) et testé automatiquement par GitHub Actions.

**Chiffres clés vérifiés.**

::: {.kpis}
- **4** conteneurs « healthy » (3 services + PostgreSQL)
- **3** microservices indépendants
- **11** tests unitaires réussis
- **120 → 118** stock après une commande de 2 savons
- **CI verte** : 3 jobs de tests + build et intégration
:::

::: {.callout}
**À retenir.** Une commande `POST /orders` renvoie `201` avec `notified: true` : le service Commandes a interrogé le Catalogue, réservé le stock dans PostgreSQL et déclenché la notification. Les données survivent à `docker compose down` / `up`, et la base n'est pas exposée sur l'hôte.
:::

# Matrice de conformité {#matrice}

Ce tableau relie chaque exigence du sujet à ce qui a été réalisé et à sa preuve (numéro de capture ou chemin dans le dépôt).

| Exigence du sujet | Réalisation | Preuve |
|---|---|---|
| **P1** — Diagnostic, modèle de déploiement, modèles de service | Limites, besoins, comparaison public / privé / hybride, recommandation, répartition des responsabilités | Partie 1 ; `docs/img/archi-cible.png` |
| **P2** — Installer Docker Desktop | Docker Desktop (WSL 2), moteur en fonctionnement | Capture 1 |
| **P2** — `docker --version`, `docker run hello-world` | Commandes exécutées, *Hello from Docker!* | Capture 2 |
| **P2** — Dépôt GitHub | Code versionné et poussé sur `main` | `github.com/MotriTN/mini-projet-cloud` |
| **P3** — Application conteneurisée | API Flask « Catalogue » (`GET /products` + page web) | `catalogue/app.py` |
| **P3** — Dockerfile commenté | Image slim, utilisateur non-root, healthcheck, Gunicorn | `catalogue/Dockerfile` |
| **P3** — `docker build` / `docker run` | Build réussi, application sur http://localhost:8000 | Captures 3 et 4 |
| **P4** — Conception (≥ 3 services, API REST, persistance propre) | Catalogue, Commandes, Notifications ; *database per service* | §4.1 ; `docs/img/microservices.png` |
| **P4** — Orchestration Docker Compose | 4 conteneurs « healthy », dépendances par healthcheck | `docker-compose.yml` ; Captures 5 et 8 |
| **P4** — Communication entre services | `POST /orders` → 201, stock 120 → 118, notification | Captures 6 et 7 ; §4.4 |
| **P4** — Justification des choix | Tableau des choix techniques | §4.3 |
| **Bonus 1** — PostgreSQL conteneurisé | Service `db`, `init.sql`, `/health` → `"storage": "postgresql"` | `db/init.sql` ; Capture 9 |
| **Bonus 2** — Compose avancé | Volumes, variables, réseaux `frontend` / `backend`, healthchecks | `docker-compose.yml`, `.env.example` ; Capture 10 |
| **Bonus 3** — CI GitHub Actions | 3 jobs de tests + build et intégration, exécution verte | `.github/workflows/ci.yml` ; Capture 11 |
| **Vidéo** — Démonstration de 5 à 10 min | Plan minuté de la démonstration | Section « Vidéo de démonstration » |

# PARTIE 1 — Diagnostic et choix du modèle Cloud

## 1.1 Analyse de la situation actuelle

### Limites de l'infrastructure actuelle

| Limite | Conséquence pour la PME |
|---|---|
| Serveur physique unique et vieillissant (SPOF) | Toute panne matérielle rend le site indisponible ; aucune redondance. |
| Capacité fixe, pas d'élasticité | Le site plante lors des pics (Ramadan, fêtes de fin d'année) : perte directe de chiffre d'affaires. |
| Base MySQL locale sans sauvegarde externalisée | Perte de données lors de la dernière panne ; aucun plan de reprise (PRA). |
| Hébergement dans les locaux | Coûts d'électricité, climatisation, maintenance et remplacement du matériel en hausse (CAPEX). |
| Application monolithique | Une mise à jour ou un bug sur une fonction bloque tout le site ; déploiements risqués. |
| Envoi manuel des newsletters | Perte de temps pour le community manager, pas de segmentation ni de suivi. |
| Aucune analyse des données clients | Impossible de comprendre le comportement d'achat ni de personnaliser les offres. |
| Absence de supervision (monitoring) | Les pannes sont découvertes par les clients ; aucune alerte ni métrique de performance. |
| Équipe réduite (2 développeurs) | Pas de compétence dédiée à l'administration système et à la sécurité 24/7. |

### Besoins fonctionnels

| # | Besoin fonctionnel |
|---|---|
| BF1 | Consulter le catalogue de produits (liste, détail, stock). |
| BF2 | Gérer le panier et passer des commandes. |
| BF3 | Envoyer automatiquement un email de confirmation de commande. |
| BF4 | Envoyer des newsletters et campagnes promotionnelles segmentées. |
| BF5 | Analyser le comportement des clients (tableaux de bord, ventes, produits populaires). |
| BF6 | Personnaliser les offres (recommandations, codes promo ciblés). |
| BF7 | Gérer la comptabilité et la facturation. |
| BF8 | Permettre aux développeurs de tester et déployer de nouvelles versions. |

### Besoins non fonctionnels

| # | Besoin non fonctionnel | Objectif |
|---|---|---|
| BNF1 | Scalabilité / élasticité | Absorber les pics de trafic ×5 à ×10 lors des campagnes. |
| BNF2 | Haute disponibilité | Disponibilité ≥ 99,5 %, pas de point de défaillance unique. |
| BNF3 | Durabilité des données | Sauvegardes automatiques quotidiennes, restauration rapide. |
| BNF4 | Sécurité | HTTPS, gestion des secrets, contrôle d'accès, conformité (loi tunisienne n°2004-63 sur les données personnelles). |
| BNF5 | Maîtrise des coûts | Passage du CAPEX à l'OPEX, paiement à l'usage, budget PME limité. |
| BNF6 | Maintenabilité | Services indépendants, déploiement automatisé (CI/CD). |
| BNF7 | Performance | Temps de réponse < 2 s même en période de pic. |
| BNF8 | Simplicité d'exploitation | Adaptée à une équipe de 2 développeurs sans administrateur dédié. |
| BNF9 | Supervision | Métriques, journaux centralisés et alertes en cas de panne. |

## 1.2 Choix du modèle de déploiement Cloud

### Comparaison des trois modèles

| Critère | Cloud public | Cloud privé | Cloud hybride |
|---|---|---|---|
| **Budget** | Très faible : pas d'investissement matériel, paiement à l'usage, offres gratuites | Très élevé : serveurs, virtualisation, licences, personnel | Moyen à élevé : il faut maintenir une partie privée |
| **Sécurité** | Bonne : sécurité physique et réseau assurée par le fournisseur (responsabilité partagée) | Contrôle total, mais dépend des compétences internes (faibles ici) | Données sensibles en privé, reste en public ; complexité de sécurisation des liens |
| **Flexibilité / élasticité** | Excellente : auto-scaling quasi illimité pour les pics | Limitée à la capacité achetée | Bonne (cloud bursting), mais complexe à configurer |
| **Compétences internes requises** | Faibles : services managés (PaaS, DBaaS, SaaS) | Fortes : administration système, réseau, virtualisation | Très fortes : maîtrise des deux mondes + interconnexion |
| **Délai de mise en œuvre** | Immédiat (minutes) | Long (semaines à mois) | Long |
| **Adéquation à la PME** | Très bonne | Faible | Surdimensionnée |

### Recommandation : Cloud public

Nous recommandons le **Cloud public**, pour les raisons suivantes :

- **Budget** : la PME n'a pas les moyens d'investir dans un datacenter privé. Le Cloud public transforme les coûts fixes (CAPEX) en coûts variables (OPEX) et propose des offres gratuites ou à très faible coût pour démarrer.
- **Flexibilité** : le problème principal (site qui plante lors des pics) est résolu par l'élasticité native du Cloud public : on ajoute des instances pendant le Ramadan et on les retire ensuite.
- **Sécurité** : la sécurité physique, les correctifs d'infrastructure et la redondance sont assurés par le fournisseur, souvent mieux qu'en interne. Les données clients ne sont pas d'une sensibilité extrême (pas de données de santé ni bancaires stockées : le paiement est délégué à une passerelle comme Konnect ou Flouci), ce qui ne justifie pas un cloud privé.
- **Compétences internes** : avec 2 développeurs et aucun administrateur système, les services managés réduisent fortement la charge d'exploitation.
- **Fiabilité des données** : les bases managées (DBaaS) offrent des sauvegardes automatiques, ce qui évite de reproduire la perte de données subie.

Le cloud hybride pourrait être envisagé plus tard si la PME devait conserver des données réglementées sur site, mais ce n'est pas le cas aujourd'hui.

::: {.callout}
**À retenir.** Le Cloud public est le seul modèle qui règle à la fois les pics de trafic (élasticité), la perte de données (DBaaS sauvegardé) et le manque de compétences internes (services managés), sans investissement initial.
:::

### Schéma d'architecture cible

![Architecture cible de la PME sur le Cloud public](img/archi-cible.png)

## 1.3 Choix du modèle de service

### Correspondance besoins / modèles de service

| Besoin | Modèle | Solution proposée | Justification |
|---|---|---|---|
| BF1-BF2 : Catalogue et commandes (site e-commerce) | **PaaS / CaaS** | Conteneurs managés (Azure Container Apps, Google Cloud Run, AWS ECS) | On déploie un conteneur sans gérer l'OS ni le serveur ; HTTPS et redéploiement automatiques. |
| BF3 : Email de confirmation | **FaaS** (cible) / PaaS (prototype) | Fonction serverless (AWS Lambda, Azure Functions) + API email | Code exécuté uniquement à chaque commande : facturation à l'appel, mise à l'échelle automatique. |
| Stockage des produits, clients, commandes | **DBaaS** | PostgreSQL managé (Azure Database, AWS RDS, Supabase) ou MongoDB Atlas | Base managée : sauvegardes, haute disponibilité et mises à jour gérées par le fournisseur. Corrige la perte de données. |
| BF4 : Newsletters | **SaaS** | Brevo ou Mailchimp | Logiciel prêt à l'emploi pour le community manager, aucune ligne de code. |
| BF5-BF6 : Analyse clients et personnalisation | **SaaS** | Google Analytics 4 + Looker Studio | Tableaux de bord prêts à l'emploi, gratuits. |
| BF7 : Comptabilité | **SaaS** | Logiciel de comptabilité en ligne + Google Workspace | Le comptable utilise directement l'application, accessible partout. |
| BF8 : Tests, administration, tâches batch | **IaaS** | Machine virtuelle Linux (Azure VM, AWS EC2) avec Docker | Contrôle total de l'OS pour les développeurs (tests, scripts, outils spécifiques). |
| Code source et CI/CD | **SaaS** (outils DevOps) | GitHub + GitHub Actions | Versionnage et pipeline de déploiement automatisé. |
| Supervision (BNF9) | **SaaS** | Grafana Cloud, UptimeRobot, Azure Monitor | Tableaux de bord et alertes sans infrastructure à gérer. |
| Charges très spécifiques (non retenu) | **BMaaS** | Serveur physique dédié loué | Non justifié pour une PME : utile seulement pour des charges très lourdes ou des contraintes de licence. |

### Tableau de répartition des responsabilités

Légende : **C** = Client (la PME), **F** = Fournisseur Cloud.

| Couche | On-premise (actuel) | BMaaS | IaaS | PaaS / CaaS | FaaS | DBaaS | SaaS |
|---|---|---|---|---|---|---|---|
| Données et contenu | C | C | C | C | C | C | C |
| Comptes et accès utilisateurs | C | C | C | C | C | C | C |
| Application / code | C | C | C | C | C | F | F |
| Runtime / middleware | C | C | C | F | F | F | F |
| Système d'exploitation | C | C | C | F | F | F | F |
| Virtualisation | C | C | F | F | F | F | F |
| Serveurs physiques | C | F | F | F | F | F | F |
| Stockage | C | F | F | F | F | F | F |
| Réseau | C | F | F | F | F | F | F |
| Datacenter (énergie, sécurité physique) | C | F | F | F | F | F | F |

Pour le DBaaS, le moteur de base de données est géré par le fournisseur, mais le schéma, les requêtes et les règles d'accès (RLS) restent sous la responsabilité de la PME.

# PARTIE 2 — Mise en place de l'environnement Docker

## Installation et vérification

1. Installation de **Docker Desktop** pour Windows (moteur WSL 2), puis démarrage : statut « Engine running ».
2. Vérification en ligne de commande :
   ```bash
   docker --version
   docker run hello-world
   ```
   L'image `hello-world` est téléchargée depuis Docker Hub, puis un conteneur est créé et exécuté. Il affiche *Hello from Docker!* : le moteur, le client et l'accès au registre fonctionnent.
3. Création du dépôt **GitHub** et premier envoi du code :
   ```bash
   git init -b main
   git add .
   git commit -m "Mini-projet cloud : microservices"
   git remote add origin https://github.com/MotriTN/mini-projet-cloud.git
   git push -u origin main
   ```
4. Premier conteneur : voir la Partie 3 (service Catalogue).

## Concepts clés

| Concept | Définition |
|---|---|
| **Image** | Modèle en lecture seule (système de fichiers + application + dépendances), construit à partir d'un Dockerfile. |
| **Conteneur** | Instance en cours d'exécution d'une image, isolée des autres processus, légère et rapide à démarrer. |
| **Registre** | Dépôt d'images (Docker Hub), d'où proviennent `hello-world`, `python` et `postgres`. |
| **Conteneur vs VM** | Un conteneur partage le noyau de l'hôte : il démarre en quelques secondes et consomme peu de ressources. Une VM embarque un OS complet. |

## Livrables

![Capture 1 : Docker Desktop avec le moteur en fonctionnement (et les conteneurs du projet).](captures/capture1.png)

![Capture 2 : terminal avec `docker --version` et `docker run hello-world`.](captures/capture2.png)

- **Dépôt GitHub** : `https://github.com/MotriTN/mini-projet-cloud`

# PARTIE 3 — Développer une application Docker

## Application choisie

API REST **Python Flask** : le **service Catalogue** (`catalogue/`). Il expose `GET /products` en JSON et une page web listant les produits artisanaux. Lancé seul, il stocke ses données dans un fichier JSON. Il est ensuite réutilisé comme premier microservice de la Partie 4.

## Dockerfile

```dockerfile
FROM python:3.12-slim
RUN useradd -m -u 1000 appuser          # le conteneur ne tourne pas en root
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY --chown=appuser:appuser . .
RUN mkdir -p /app/data && chown -R appuser:appuser /app/data
USER appuser
ENV PORT=8000 PYTHONUNBUFFERED=1
EXPOSE 8000
HEALTHCHECK --interval=15s --timeout=3s --retries=3 CMD python -c "...urlopen('http://localhost:8000/health')"
CMD ["sh", "-c", "gunicorn -b 0.0.0.0:${PORT} -w 2 --timeout 60 app:app"]
```

| Choix | Justification |
|---|---|
| Image `python:3.12-slim` | Image officielle et légère, donc construction rapide et surface d'attaque réduite. |
| `requirements.txt` copié avant le code | Exploite le cache des couches : les dépendances ne sont réinstallées que si elles changent. |
| Utilisateur non-root | Bonne pratique de sécurité. |
| `HEALTHCHECK` | Docker connaît l'état réel de l'application (healthy / unhealthy). |
| Gunicorn | Serveur WSGI de production, 2 workers. |

## Construction et exécution

```bash
cd catalogue
docker build -t mon-app .
docker run -p 8000:8000 mon-app
```

Vérification : **http://localhost:8000** affiche le tableau des produits, et **http://localhost:8000/products** renvoie la liste en JSON.

## Livrables

- Code source : `catalogue/app.py` ; Dockerfile : `catalogue/Dockerfile`.

![Capture 3 : sortie de `docker build -t mon-app .` (build réussi).](captures/capture3.png)

![Capture 4 : application dans le navigateur sur http://localhost:8000.](captures/capture4.png)

# PARTIE 4 — Architecture microservices

## 4.1 Conception

![Architecture microservices du prototype (Docker Compose)](img/microservices.png)

| Service | Rôle | Endpoints | Persistance | Port hôte |
|---|---|---|---|---|
| **Catalogue** | Gestion des produits et du stock | `GET /products`, `GET /products/{id}`, `POST /products/{id}/reserve`, `GET /health` | PostgreSQL (conteneur `db`), ou JSON en mode autonome | 8000 |
| **Commandes** | Gestion des commandes | `POST /orders`, `GET /orders`, `GET /orders/{id}`, `GET /health` | SQLite (`orders.db`) sur le volume `orders-data` | 8001 |
| **Notifications** | Gestion des notifications | `POST /notify`, `GET /notifications`, `GET /health` | `notifications.json` sur le volume `notifications-data` | 8002 |
| **db** | Base de données du Catalogue | port 5432 (interne) | volume `pgdata` | non exposé |

Chaque service possède **son propre Dockerfile**, **sa propre persistance** (principe *database per service* : aucun service ne lit les données d'un autre) et **une API REST**.

### Description détaillée des services

**Service Catalogue.** Il expose le catalogue de la PME : savons, huiles essentielles et cosmétiques. `POST /products/{id}/reserve` décrémente le stock avec une requête SQL **atomique** (`UPDATE … SET stock = stock - n WHERE stock >= n`). Deux commandes simultanées ne peuvent donc pas vendre le même article, et un stock insuffisant renvoie le code 409. La variable `DATABASE_URL` choisit PostgreSQL ; sans elle, le service fonctionne seul avec un fichier JSON (Partie 3).

**Service Commandes.** Il reçoit `{email, items:[{product_id, quantity}]}`. Pour chaque article, il **appelle le Catalogue en HTTP** pour vérifier l'existence et le stock, puis il calcule le total et réserve le stock. Il enregistre ensuite la commande dans SQLite et **appelle le service Notifications**. Une panne des notifications ne bloque pas la vente : la commande est enregistrée avec `notified: false` (résilience). Une indisponibilité du Catalogue renvoie le code 503.

**Service Notifications.** Il reçoit `{to, subject, message, order_id}` et journalise l'email dans `notifications.json`. Faute de serveur SMTP local, l'envoi est simulé. Si la variable `RESEND_API_KEY` est définie, l'email est réellement envoyé via une API HTTP.

### Flux de communication

```
Client ──POST /orders──▶ commandes ──GET  http://catalogue:8000/products/1──────▶ catalogue ──SQL──▶ db
                                    ──POST http://catalogue:8000/products/1/reserve▶ catalogue
                                    ──POST http://notifications:8000/notify────────▶ notifications
Client ◀── 201 {id, total, status:"confirmée", notified:true}
```

Exemple (Postman) :

```http
POST http://localhost:8001/orders
Content-Type: application/json

{"email": "client@example.tn", "items": [{"product_id": 1, "quantity": 2}]}
```

Réponse :

```json
{"id": 1, "email": "client@example.tn", "total": 17.0, "status": "confirmée", "notified": true,
 "items": [{"product_id": 1, "name": "Savon à l'huile d'olive", "quantity": 2, "unit_price": 8.5}]}
```

Après la commande, `GET http://localhost:8000/products/1` indique un stock passé de 120 à **118**, et `GET http://localhost:8002/notifications` contient l'email de confirmation. Les trois services ont donc communiqué.

::: {.callout}
**À retenir.** Les services ne partagent aucune base : ils communiquent uniquement par leurs API REST, en s'adressant les uns aux autres par leur nom de service (DNS interne de Docker).
:::

## 4.2 Déploiement avec Docker Compose

Le fichier `docker-compose.yml` décrit toute la pile (4 conteneurs). On la lance avec :

```bash
docker compose up -d --build
docker ps
```

Points clés :

- **Communication par le réseau Docker** : Compose crée des réseaux sur lesquels chaque service est joignable par **son nom** grâce au DNS interne (`http://catalogue:8000`, `db:5432`). Aucune adresse IP n'est codée en dur.
- **Ordre de démarrage** : `depends_on` avec `condition: service_healthy`. Le Catalogue attend que PostgreSQL soit prêt (`pg_isready`), et Commandes attend que Catalogue et Notifications soient *healthy*.
- **Redémarrage automatique** : `restart: unless-stopped`.

## Livrables

![Capture 5 : `docker ps` montrant les 4 conteneurs « Up (healthy) ».](captures/capture5.png)

![Capture 6 : `curl -i -X POST /orders` → réponse 201 avec `notified: true`.](captures/capture6.png)

![Capture 7 : stock décrémenté de 120 à 118 (`/products/1`) : preuve de la communication.](captures/capture7.png)

![Capture 8 : Docker Desktop, onglet Containers, projet `pme-microservices`.](captures/capture8.png)

## 4.3 Justification des choix techniques

| Choix | Justification |
|---|---|
| **Python / Flask** | Framework léger, adapté à des microservices REST ; facile à maîtriser pour une équipe de 2 développeurs. |
| **Docker** | Même environnement partout (poste développeur, CI, Cloud) : la même image fonctionne partout. |
| **Docker Compose** | Décrit l'architecture complète dans un seul fichier versionné (*Infrastructure as Code*) et la lance en une commande. |
| **PostgreSQL** (Catalogue) | SGBD relationnel robuste, transactions ACID pour le stock ; c'est le même moteur que les offres DBaaS du Cloud cible. |
| **SQLite** (Commandes) | Base embarquée sans serveur, transactionnelle ; montre qu'avec les microservices chaque service choisit sa propre persistance. |
| **JSON** (Notifications) | Simple journal d'envois, suffisant pour ce besoin. |
| **REST / HTTP synchrone** | Simple, standard et testable avec Postman. Évolution possible : une file de messages (RabbitMQ) pour les notifications asynchrones. |
| **Variables d'environnement** | Configuration externe (12-factor) : aucune URL ni mot de passe dans le code. |
| **Healthchecks** | Supervision de base intégrée à Docker, qui répond au problème « absence de supervision ». |

**Du prototype au Cloud :** les mêmes images peuvent être envoyées sur un registre (Docker Hub, GitHub Container Registry), puis déployées telles quelles sur un service de conteneurs managé (Azure Container Apps, Google Cloud Run). PostgreSQL serait alors remplacé par une offre DBaaS. C'est l'architecture cible de la Partie 1.

## 4.4 Scénarios de test et résilience {#scenarios}

Chaque scénario ci-dessous est confirmé par le code de `commandes/app.py` et, sauf mention contraire, par un test automatisé.

| # | Scénario | Requête ou condition | Résultat attendu | Preuve |
|---|---|---|---|---|
| 1 | Commande nominale | produit 1, quantité 2 | **201**, `status: "confirmée"`, `notified: true` ; stock 120 → 118 ; notification journalisée | `test_create_order_calls_catalogue_and_notifies` ; test d'intégration de la CI ; Captures 6 et 7 |
| 2 | Rupture de stock | produit 6 (néroli, stock 0) | **409** « Stock insuffisant » ; rien n'est réservé | `test_out_of_stock` ; `test_reserve_out_of_stock` (Catalogue) |
| 3 | Produit inconnu | produit 99 | **404** « Produit 99 introuvable » | `test_unknown_product` |
| 4 | Requête incomplète | corps vide | **400** « Champs requis » | `test_validation` |
| 5 | Catalogue indisponible | Catalogue arrêté | **503** « Service Catalogue indisponible » ; aucune commande créée | Code : `except requests.RequestException` (non couvert par les 11 tests) |
| 6 | Notifications indisponible | Notifications arrêté | **201** : commande enregistrée avec `notified: false` | Code : bloc « Notification » (non couvert par les 11 tests) |

::: {.callout}
**À retenir.** Une panne d'un service secondaire ne bloque pas la vente : si les notifications tombent, la commande est tout de même enregistrée et pourra être notifiée plus tard. Une panne du Catalogue est signalée proprement (503) au lieu de produire une erreur opaque.
:::

# Activités bonus

## Bonus 1 — Base de données PostgreSQL conteneurisée

- Service `db` (image officielle `postgres:16-alpine`) dans `docker-compose.yml`.
- Le script `db/init.sql`, monté dans `/docker-entrypoint-initdb.d/`, crée la table `products` et insère les produits au premier démarrage.
- Le Catalogue s'y connecte via `DATABASE_URL=postgresql://pme:…@db:5432/catalogue`.
- Vérification : `http://localhost:8000/health` renvoie `"storage": "postgresql"`, ou :
  ```bash
  docker compose exec db psql -U pme -d catalogue -c "SELECT id, name, stock FROM products;"
  ```

![Capture 9 : résultat de la requête `psql` et `/health` du catalogue.](captures/capture9.png)

## Bonus 2 — Docker Compose avancé

| Fonctionnalité | Mise en œuvre |
|---|---|
| **Volumes persistants** | `pgdata` (PostgreSQL), `orders-data` (SQLite), `notifications-data` (JSON). Les données survivent à `docker compose down` et ne sont effacées qu'avec `down -v`. |
| **Variables d'environnement** | Identifiants PostgreSQL, ports et clé API paramétrés par `${VAR:-défaut}` et un fichier `.env` (modèle : `.env.example`, non versionné pour les secrets). |
| **Réseaux personnalisés** | `frontend` (services exposés aux clients) et `backend` (communication interne et base de données). PostgreSQL n'est **pas exposé** sur l'hôte : il est seulement joignable depuis `backend`. |
| **Healthchecks et dépendances** | `pg_isready` pour `db`, `/health` pour chaque service, `depends_on: condition: service_healthy`. |

Démonstration de la persistance : passer une commande, exécuter `docker compose down` puis `docker compose up -d`. La commande et le stock modifié sont toujours présents.

![Capture 10 : `docker volume ls` et `docker network ls`.](captures/capture10.png)

## Bonus 3 — CI avec GitHub Actions

Le workflow `.github/workflows/ci.yml` s'exécute à chaque `push` et `pull request` :

1. **tests** : `pytest` pour chaque service (matrice de 3 jobs, 11 tests unitaires).
2. **build-and-integration** : `docker compose build` construit les images, `docker compose up -d --wait` lance la pile complète avec PostgreSQL, puis un **test d'intégration** passe une commande réelle. Il vérifie `notified: true`, la baisse du stock à 118 et la présence de la notification.

![Capture 11 : exécution réussie (verte) dans l'onglet Actions du dépôt.](captures/capture11.png)

# Vidéo de démonstration (plan, 5 à 10 minutes)

| Durée | Contenu |
|---|---|
| 0:00 – 1:00 | Présentation du groupe, contexte de la PME et problèmes identifiés. |
| 1:00 – 2:30 | Stratégie : Cloud public recommandé, modèles de service, schéma de l'architecture cible. |
| 2:30 – 3:30 | Docker Desktop, `docker --version`, `docker run hello-world`, dépôt GitHub. |
| 3:30 – 4:30 | Partie 3 : Dockerfile, `docker build`, `docker run -p 8000:8000`, page dans le navigateur. |
| 4:30 – 7:00 | Partie 4 : `docker-compose.yml`, `docker compose up -d`, `docker ps`, Postman `POST /orders`, stock décrémenté, notification reçue ; un produit en rupture renvoie 409. |
| 7:00 – 8:30 | Bonus : requête `psql`, persistance après `down`/`up`, réseaux et volumes, CI verte sur GitHub. |
| 8:30 – 9:30 | Conclusion et perspectives. |

# Conclusion

La migration vers un **Cloud public** répond directement aux problèmes de la PME :

- l'élasticité absorbe les pics de trafic ;
- les bases managées (DBaaS) suppriment le risque de perte de données ;
- les SaaS automatisent les newsletters, l'analyse client et la supervision ;
- le modèle OPEX réduit les coûts.

Le prototype démontre les briques techniques de cette stratégie. Trois microservices indépendants, chacun avec sa propre persistance, sont conteneurisés avec Docker, orchestrés par Docker Compose (réseaux, volumes, variables, healthchecks) et validés automatiquement par GitHub Actions. Les mêmes images peuvent être déployées sans modification sur un service de conteneurs managé.

**Perspectives :** passerelle API unique (Nginx / Traefik), file de messages pour les notifications, authentification des clients, supervision (Prometheus / Grafana), puis déploiement Cloud et mise à l'échelle automatique.

# Annexe A — Déploiement Cloud réel (réalisé avant la mise à jour du sujet)

Avant la mise à jour des consignes, nous avions déployé le prototype sur de véritables ressources Cloud gratuites. Ce travail n'est plus exigé, mais il prolonge l'architecture cible de la Partie 1 : **les mêmes images Docker** tournent en local avec Docker Desktop **et** sur un PaaS Cloud.

## A.1 IaaS : machine virtuelle Linux dans le Cloud

Oracle Cloud (vérification par carte bancaire) et Azure for Students (compte institutionnel non éligible) n'ayant pas pu être activés, nous avons utilisé une **VM Linux GitHub Codespaces** : 2 cœurs, 8 Go de RAM, Ubuntu, hébergée sur Azure et incluse dans le GitHub Student Pack. Nous l'avons administrée en **SSH** (`gh codespace ssh`), puis nous y avons installé et testé Docker (`docker --version`, `docker run hello-world`, build et exécution de l'application, `docker ps -a`).

![VM cloud GitHub Codespaces disponible](captures/annexe-codespaces-vm.png)

![Docker installé et testé sur la VM via SSH](captures/annexe-codespaces-docker.png)

## A.2 PaaS / CaaS : les 3 microservices sur Render

Les trois services ont été déployés comme **trois conteneurs Docker séparés** sur **Render** (offre gratuite, région Frankfurt), à partir du dépôt GitHub. Hugging Face Spaces exige désormais un abonnement payant pour les Spaces Docker (erreur `402 Payment Required`), d'où le choix de Render. La configuration se trouve dans `annexe-cloud/render.yaml`, et le script de déploiement par API dans `annexe-cloud/deploy_render.py`.

- Catalogue : `https://motritn-pme-catalogue.onrender.com`
- Commandes : `https://motritn-pme-commandes.onrender.com`
- Notifications : `https://motritn-pme-notifications.onrender.com`

Les services gratuits se mettent en veille après 15 minutes d'inactivité : le premier appel peut prendre environ 30 secondes.

![Déploiement Render « live » et service en HTTPS](captures/annexe-render-live.png)

![Catalogue en ligne dans le navigateur](captures/annexe-render-catalogue.png)

![POST /orders sur le service Commandes déployé : réponse 201](captures/annexe-render-post-orders.png)

![Stock décrémenté et notification envoyée : communication entre services dans le Cloud](captures/annexe-render-communication.png)

![Pipeline GitHub Actions de l'époque : tests, build puis déploiement sur Render](captures/annexe-ci-render.png)

Remarque : certaines captures de cette annexe ont été générées à partir des sorties réelles des commandes et des API (et non par capture d'écran manuelle).

# Annexe B — Utilisation de l'IA

Ce projet a été réalisé avec l'aide d'un assistant IA (**Claude**, Anthropic), utilisé comme outil d'accompagnement :

- **Rédaction et code** : aide à l'écriture des microservices, des Dockerfiles, du fichier Docker Compose, du workflow GitHub Actions et d'une première version de ce rapport.
- **Déploiement et dépannage** : exécution des tests, diagnostic des erreurs, adaptation au nouveau sujet (Docker Desktop, PostgreSQL conteneurisé, Compose avancé) et déploiement Cloud de l'Annexe A.

**Notre rôle :** création des comptes (GitHub, Render), choix entre les solutions proposées, exécution sur nos postes avec Docker Desktop, réalisation des captures d'écran des Parties 2 à 4, vérification des résultats, relecture du rapport et soutenance. L'historique Git du dépôt (commits co-signés par l'assistant) permet de retracer ces contributions.
