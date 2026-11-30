-- Bonus 1 - Base PostgreSQL du service Catalogue
-- Exécuté automatiquement au premier démarrage du conteneur `db`
-- (monté dans /docker-entrypoint-initdb.d/)
CREATE TABLE IF NOT EXISTS products (
  id       INTEGER PRIMARY KEY,
  name     TEXT          NOT NULL,
  category TEXT          NOT NULL,
  price    NUMERIC(10,2) NOT NULL,
  stock    INTEGER       NOT NULL DEFAULT 0 CHECK (stock >= 0)
);

INSERT INTO products (id, name, category, price, stock) VALUES
  (1, 'Savon à l''huile d''olive',     'Savons',                8.50, 120),
  (2, 'Huile essentielle de romarin',  'Huiles essentielles',  22.00,  45),
  (3, 'Eau de fleur d''oranger',       'Cosmétiques naturels', 12.00,  80),
  (4, 'Huile de figue de barbarie',    'Cosmétiques naturels', 65.00,  15),
  (5, 'Savon noir au ghassoul',        'Savons',               10.00,  60),
  (6, 'Huile essentielle de néroli',   'Huiles essentielles',  48.00,   0)
ON CONFLICT (id) DO NOTHING;
