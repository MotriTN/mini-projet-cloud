---
title: "Cloudifier une PME e-business avec une architecture microservices"
subtitle: "Mini-projet Cloud Computing — 3ème année E-business — Enseignant : M. Kais LOUKIL"
author: "Groupe : NOM Prénom 1 · NOM Prénom 2 · NOM Prénom 3 · NOM Prénom 4"
date: "Novembre 2026"
lang: fr
---

# Introduction

Une PME tunisienne de vente en ligne de produits artisanaux (cosmétiques naturels, huiles essentielles, savons) souhaite moderniser son infrastructure. En tant que consultants juniors en transformation digitale, nous proposons une migration vers le Cloud fondée sur une architecture microservices, et nous la démontrons par un prototype déployé exclusivement sur des ressources gratuites (VM cloud GitHub Codespaces, Render, Supabase, GitHub, GitHub Actions).

Ce dossier comprend : (1) le diagnostic et le choix du modèle Cloud, (2) la création d'une VM IaaS, (3) le déploiement d'un conteneur Docker, (4) la conception et le déploiement de l'architecture microservices, ainsi que les trois activités bonus.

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

## 1.2 Choix du modèle de déploiement Cloud

### Comparaison des trois modèles

| Critère | Cloud public | Cloud privé | Cloud hybride |
|---|---|---|---|
| **Budget** | Très faible : pas d'investissement matériel, paiement à l'usage, offres gratuites | Très élevé : serveurs, virtualisation, licences, personnel | Moyen à élevé : il faut maintenir une partie privée |
| **Sécurité** | Bonne : sécurité physique et réseau assurée par le fournisseur (responsabilité partagée) | Contrôle total, mais dépend des compétences internes (faibles ici) | Données sensibles en privé, reste en public ; complexité de sécurisation des liens |
| **Flexibilité / élasticité** | Excellente : auto-scaling quasi illimité pour les pics | Limitée à la capacité achetée | Bonne (cloud bursting), mais complexe à configurer |
| **Compétences internes requises** | Faibles : services managés (PaaS, DBaaS, SaaS) | Fortes : administration système, réseau, virtualisation | Très fortes : maîtrise des deux mondes + interconnexion |
| **Délai de mise en œuvre** | Immédiat (minutes) | Long (semaines à mois) | Long |
| **Adéquation à la PME** | ✅ Très bonne | ❌ Faible | ⚠️ Surdimensionné |

### Recommandation : Cloud public

Nous recommandons le **Cloud public**, pour les raisons suivantes :

- **Budget** : la PME n'a pas les moyens d'investir dans un datacenter privé. Le Cloud public transforme les coûts fixes (CAPEX) en coûts variables (OPEX) et propose des offres gratuites suffisantes pour démarrer (Oracle Always Free, Supabase Free, Render).
- **Flexibilité** : le problème principal (site qui plante lors des pics) est résolu par l'élasticité native du Cloud public : on ajoute des instances pendant le Ramadan et on les retire ensuite.
- **Sécurité** : la sécurité physique, les correctifs d'infrastructure et la redondance sont assurés par le fournisseur, souvent mieux qu'en interne. Les données clients ne sont pas d'une sensibilité extrême (pas de données de santé ni bancaires stockées : le paiement est délégué à une passerelle comme Konnect ou Flouci), ce qui ne justifie pas un cloud privé.
- **Compétences internes** : avec 2 développeurs et aucun administrateur système, les services managés réduisent fortement la charge d'exploitation.
- **Fiabilité des données** : les bases managées (DBaaS) offrent des sauvegardes automatiques, ce qui évite de reproduire la perte de données subie.

Le cloud hybride pourrait être envisagé plus tard si la PME devait conserver des données réglementées sur site, mais ce n'est pas le cas aujourd'hui.

### Schéma d'architecture cible

![Architecture cible de la PME sur le Cloud public](img/archi-cible.png)

## 1.3 Choix du modèle de service

### Correspondance besoins / modèles de service

| Besoin | Modèle | Solution proposée | Justification |
|---|---|---|---|
| BF1-BF2 : Catalogue et commandes (site e-commerce) | **PaaS / CaaS** | Render (Docker) | On déploie un conteneur sans gérer l'OS ni le serveur ; HTTPS et redéploiement automatiques. |
| BF3 : Email de confirmation | **FaaS** (cible) / PaaS (prototype) | Fonction serverless (Supabase Edge Functions, AWS Lambda) + API email (Resend) | Code exécuté uniquement à chaque commande : facturation à l'appel, mise à l'échelle automatique. |
| Stockage des produits, clients, commandes | **DBaaS** | Supabase (PostgreSQL) ou MongoDB Atlas | Base managée : sauvegardes, haute disponibilité et mises à jour gérées par le fournisseur. Corrige la perte de données. |
| BF4 : Newsletters | **SaaS** | Brevo ou Mailchimp | Logiciel prêt à l'emploi pour le community manager, aucune ligne de code. |
| BF5-BF6 : Analyse clients et personnalisation | **SaaS** | Google Analytics 4 + Looker Studio | Tableaux de bord prêts à l'emploi, gratuits. |
| BF7 : Comptabilité | **SaaS** | Logiciel de comptabilité en ligne + Google Workspace | Le comptable utilise directement l'application, accessible partout. |
| BF8 : Tests, administration, tâches batch | **IaaS** | VM Oracle Cloud Always Free (Ubuntu + Docker) | Contrôle total de l'OS pour les développeurs (tests, scripts, outils spécifiques). |
| Code source et CI/CD | **SaaS** (outils DevOps) | GitHub + GitHub Actions | Versionnage et pipeline de déploiement automatisé. |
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

# PARTIE 2 — Créer une VM Cloud gratuite (IaaS)

## Contexte du choix de la plateforme

La procédure prévue était une instance **Oracle Cloud Always Free** (VM.Standard.A1.Flex, Ubuntu 22.04, 2 OCPU / 12 Go), puis **Azure for Students** (B1s) en alternative. Nous n'avons pas pu finaliser la création de ces instances (difficultés avec la console Oracle et avec l'activation du compte Azure). Nous avons donc utilisé une **VM Linux cloud fournie par GitHub Codespaces** (incluse dans le GitHub Student Pack, hébergée sur l'infrastructure Azure). Elle répond au même besoin IaaS : une machine virtuelle Linux distante, administrée en **SSH**, sur laquelle nous installons et exécutons Docker nous-mêmes.

## Procédure réalisée

1. Création de la VM (2 vCPU, 8 Go de RAM, 32 Go de disque, Ubuntu 24.04) depuis le dépôt GitHub du projet :
   ```bash
   gh codespace create -R MotriTN/mini-projet-cloud -b main -m basicLinux32gb --idle-timeout 30m
   ```
2. Connexion SSH avec une clé générée localement :
   ```bash
   gh codespace ssh -c turbo-yodel-j99j46gj7vjfrv -- -i oracle.key
   ```
3. Vérification de Docker (préinstallé sur cette image ; sur une VM Ubuntu nue, il s'installe avec `sudo apt install -y docker.io && sudo systemctl enable --now docker`) :
   ```bash
   docker --version
   docker run hello-world
   docker ps -a
   ```
4. Déploiement de l'application sur la VM (même image que pour le PaaS) :
   ```bash
   cd mini-projet-cloud/catalogue
   docker build -t mon-app .
   docker run -d -p 8000:7860 mon-app
   curl localhost:8000/health      # {"service":"catalogue","status":"ok"}
   ```

## Résultats

- **VM** : GitHub Codespace `turbo-yodel-j99j46gj7vjfrv` (2 cœurs, 8 Go RAM, Ubuntu 24.04.5 LTS, x86_64)
- ![Capture 1 : VM cloud créée et disponible (état « Available »).](captures/capture1.png)
- ![Capture 2 : terminal SSH avec `docker --version`, `hello-world`, l'application et `docker ps -a`.](captures/capture2.png)

**Remarque :** une VM IaaS classique (Oracle, Azure, AWS) offre en plus une IP publique fixe et un contrôle total du réseau. Les commandes Docker utilisées ici sont identiques sur ces plateformes.

# PARTIE 3 — Déployer un conteneur Docker

## Application choisie

API REST **Python Flask** : le **Service Catalogue** (`catalogue/`). Elle expose `GET /products` et une page web listant les produits. Elle est réutilisée comme premier microservice de la Partie 4.

## Dockerfile

```dockerfile
FROM python:3.12-slim
RUN useradd -m -u 1000 user          # utilisateur non-root (UID 1000)
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY --chown=user:user . .
USER user
ENV PORT=7860 PYTHONUNBUFFERED=1
EXPOSE 7860
CMD ["sh", "-c", "gunicorn -b 0.0.0.0:${PORT} -w 2 --timeout 60 app:app"]
```

Choix techniques : image `slim` (légère), utilisateur non-root (sécurité), serveur WSGI **gunicorn** pour la production, port lu dans la variable `PORT` (7860 par défaut ; Render injecte sa propre valeur) : la même image fonctionne partout.

## Test local puis déploiement

```bash
cd catalogue
docker build -t mon-app .
docker run -p 7860:7860 mon-app      # http://localhost:7860
```

Déploiement sur la plateforme PaaS **Render** (offre gratuite) : le fichier `render.yaml` (*Blueprint*) décrit les 3 services Docker. Render construit l'image à partir du Dockerfile du dépôt GitHub et fournit une URL HTTPS.

> Remarque : Hugging Face Spaces était prévu initialement, mais l'hébergement de Spaces Docker exige désormais un abonnement PRO (erreur `402 Payment Required`). Nous avons donc choisi Render, gratuit et équivalent (PaaS/CaaS Docker). Le script `scripts/deploy_hf.py` reste dans le dépôt pour une équipe disposant d'un compte PRO.

## Résultats

- **Dépôt GitHub** : `https://github.com/MotriTN/mini-projet-cloud`
- **URL publique** : `https://motritn-pme-catalogue.onrender.com`
- ![Capture 3 : déploiement Render réussi (statut « live » renvoyé par l'API Render) et service en ligne en HTTPS.](captures/capture3.png)
- ![Capture 4 : application dans le navigateur.](captures/capture4.png)

# PARTIE 4 — Architecture microservices

## 4.1 Conception

![Architecture microservices déployée](img/microservices.png)

| Service | Rôle | Endpoints | Stockage | Service Render |
|---|---|---|---|---|
| **Catalogue** | Gérer la liste des produits et le stock | `GET /products`, `GET /products/{id}`, `POST /products/{id}/reserve`, `GET /health` | `products.json` (ou Supabase) | `motritn-pme-catalogue` |
| **Commandes** | Gérer le panier et les commandes | `POST /orders`, `GET /orders`, `GET /orders/{id}` | `orders.db` (SQLite) | `motritn-pme-commandes` |
| **Notifications** | Envoyer les emails de confirmation | `POST /notify`, `GET /notifications` | `notifications.json` | `motritn-pme-notifications` |

Chaque service possède **son propre Dockerfile**, **son propre stockage** (principe *database per service*) et **une API REST**.

### Description des services

- **Catalogue** : il expose les produits artisanaux de la PME. L'endpoint `reserve` décrémente le stock de manière contrôlée (refus avec le code 409 si le stock est insuffisant). Avec les variables `SUPABASE_URL` et `SUPABASE_KEY`, les données sont lues dans PostgreSQL au lieu du fichier JSON.
- **Commandes** : il reçoit une commande `{email, items:[{product_id, quantity}]}`. Pour chaque article, il **appelle le Catalogue en HTTP** pour vérifier l'existence et le stock, calcule le total, réserve le stock, enregistre la commande dans SQLite, puis **appelle le service Notifications**. Une panne du service Notifications ne bloque pas la commande (`notified: false`) : c'est un exemple de résilience.
- **Notifications** : il journalise chaque email dans `notifications.json`. Les hébergeurs gratuits bloquant le SMTP, l'envoi est simulé par défaut. Avec `RESEND_API_KEY`, il est réellement envoyé via l'API HTTP de Resend.

### Flux de communication (exemple)

```
Client ──POST /orders──▶ Commandes ──GET /products/1──▶ Catalogue
                                    ──POST /products/1/reserve──▶ Catalogue
                                    ──POST /notify──▶ Notifications
Client ◀── 201 {id, total, status:"confirmée", notified:true}
```

Exemple de requête (Postman) :

```http
POST https://motritn-pme-commandes.onrender.com/orders
Content-Type: application/json

{"email": "client@example.tn", "items": [{"product_id": 1, "quantity": 2}, {"product_id": 2, "quantity": 1}]}
```

Réponse obtenue :

```json
{"id": 1, "email": "client@example.tn", "total": 39.0, "status": "confirmée", "notified": true,
 "items": [{"product_id": 1, "name": "Savon à l'huile d'olive", "quantity": 2, "unit_price": 8.5},
           {"product_id": 2, "name": "Huile essentielle de romarin", "quantity": 1, "unit_price": 22.0}]}
```

Après cette commande, `GET /products/1` sur le Catalogue indique un stock passé de 120 à 118, et `GET /notifications` montre l'email de confirmation : la communication entre services est démontrée.

## 4.2 Déploiement (100 % gratuit)

Les **3 services** sont déployés comme **3 conteneurs séparés** sur **Render** (web services Docker, région Frankfurt, offre gratuite). Le service Commandes connaît les autres services via des variables d'environnement (`CATALOGUE_URL`, `NOTIFICATIONS_URL`), définies dans `render.yaml`. Le même code fonctionne donc en local avec Docker Compose et dans le Cloud.

- Catalogue : `https://motritn-pme-catalogue.onrender.com`
- Commandes : `https://motritn-pme-commandes.onrender.com`
- Notifications : `https://motritn-pme-notifications.onrender.com`
- ![Capture 5 : requête `POST /orders` → réponse 201.](captures/capture5.png)
- ![Capture 6 : `GET /products/1` montrant le stock décrémenté, et `GET /notifications`.](captures/capture6.png)

## 4.3 Choix technologiques

| Choix | Justification |
|---|---|
| **Python / Flask** | Framework léger, idéal pour des microservices REST simples ; courbe d'apprentissage faible pour les 2 développeurs. |
| **Gunicorn** | Serveur WSGI de production, plusieurs workers. |
| **Docker** | Portabilité : même image en local (Docker Desktop), sur la VM cloud et sur Render. |
| **JSON / SQLite** | Stockage par service, sans serveur, conforme au sujet. SQLite apporte des transactions pour les commandes. |
| **Communication HTTP synchrone (REST)** | Simple et lisible pour un prototype. En production, une file de messages (RabbitMQ, Pub/Sub) découplerait les notifications. |
| **Render** | Hébergement Docker gratuit (PaaS) avec HTTPS, build depuis GitHub et déploiement par API. |
| **Variables d'environnement** | Configuration selon les principes « 12-factor » : aucune URL ni secret dans le code. |
| **Tests pytest + GitHub Actions** | Qualité et déploiement automatisé à chaque `push`. |

**Limites du prototype :** le stockage fichier des services gratuits Render est éphémère (réinitialisé au redémarrage), d'où l'intérêt du bonus A avec Supabase. Les services gratuits se mettent aussi en veille (après 15 min) après une période d'inactivité, ce qui allonge le premier appel.

# Activités bonus

## Option A — Base de données Cloud (Supabase PostgreSQL)

1. Créer un projet Supabase, puis exécuter `supabase/schema.sql` dans le SQL Editor. Ce script crée la table `products`, active la RLS et insère les produits.
2. Ajouter dans l'onglet *Environment* du service Render `motritn-pme-catalogue` les variables `SUPABASE_URL` et `SUPABASE_KEY` (clé `service_role`, côté serveur uniquement).
3. `GET /health` renvoie alors `"storage": "supabase"`, et le stock est persistant.

*Option décrite mais non déployée dans ce prototype : le catalogue fonctionne avec son stockage JSON (`"storage": "json"`). Le code est prêt ; il suffit d'ajouter les deux variables pour basculer sur Supabase.*

## Option B — Orchestration avec Docker Compose

```bash
docker compose up --build
```

Cette commande lance les 3 services (Catalogue sur 7861, Commandes sur 7862, Notifications sur 7863). Dans le réseau Docker, les services se joignent par leur nom (`http://catalogue:7860`).

![Capture 8 : `docker compose ps` avec les 3 conteneurs « running ».](captures/capture8.png)

## Option C — CI/CD avec GitHub Actions

Le workflow `.github/workflows/deploy.yml` s'exécute à chaque `push` sur `main` :

1. **test** : `pytest` pour chaque service (matrice de 3 jobs, 11 tests) ;
2. **build** : construction des 3 images Docker ;
3. **deploy** : redéploiement des 3 services Render via l'API Render (`scripts/deploy_render.py`, secret `RENDER_API_KEY`) ; le job attend que chaque service soit « live ».

![Capture 9 : exécution réussie (verte) dans l'onglet Actions.](captures/capture9.png)

# Utilisation de l'IA

Ce projet a été réalisé avec l'aide d'un assistant IA (**Claude Code**, Anthropic), utilisé dans le terminal comme outil d'accompagnement :

- **Rédaction et code** : aide à l'écriture des microservices, des Dockerfiles, du fichier Docker Compose, du workflow GitHub Actions et d'une première version de ce rapport.
- **Déploiement et dépannage** : exécution des tests, diagnostic des erreurs (secret GitHub vide, Hugging Face devenu payant pour les Spaces Docker), adaptation du déploiement vers Render, mise en place de la VM cloud et de Docker en SSH.
- **Captures** : les captures 1, 2, 3, 5, 8 et 9 ont été générées à partir des sorties réelles des commandes et des API (et non par capture d'écran manuelle).

**Notre rôle :** création des comptes (GitHub, Render, Hugging Face, Oracle, Azure), choix entre les solutions proposées (Render, VM GitHub Codespaces), vérification des résultats et relecture du rapport. L'historique Git du dépôt (commits co-signés par l'assistant) permet de retracer ces contributions.

# Conclusion

La migration vers un **Cloud public** répond directement aux problèmes de la PME :

- l'élasticité absorbe les pics de trafic ;
- les services managés (DBaaS) suppriment le risque de perte de données ;
- les SaaS automatisent les newsletters et l'analyse client ;
- le modèle OPEX réduit les coûts.

L'architecture microservices, démontrée par un prototype fonctionnel, rend chaque fonction indépendante, déployable et évolutive. La chaîne CI/CD permet à une petite équipe de livrer rapidement et en sécurité.

**Perspectives :** passerelle API unique, file de messages pour les notifications, authentification des clients, tableau de bord analytique sur Supabase, et monitoring (UptimeRobot).
