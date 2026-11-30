# Service Catalogue
Gère les produits : `GET /products`, `GET /products/{id}`, `POST /products/{id}/reserve`, `GET /health`.
Persistance : PostgreSQL si `DATABASE_URL` est définie, sinon `data/products.json`.
