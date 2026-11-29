-- Bonus A - Table products pour le service Catalogue (Supabase / PostgreSQL)
-- À exécuter dans Supabase > SQL Editor
create table if not exists public.products (
  id       integer primary key,
  name     text    not null,
  category text    not null,
  price    numeric(10,2) not null,
  stock    integer not null default 0 check (stock >= 0)
);

alter table public.products enable row level security;
-- Le service utilise la clé "service_role" (côté serveur uniquement), qui contourne la RLS.
-- Aucune politique publique : la table n'est pas accessible avec la clé anon.

insert into public.products (id, name, category, price, stock) values
  (1, 'Savon à l''huile d''olive',       'Savons',               8.50, 120),
  (2, 'Huile essentielle de romarin',    'Huiles essentielles', 22.00,  45),
  (3, 'Eau de fleur d''oranger',         'Cosmétiques naturels',12.00,  80),
  (4, 'Huile de figue de barbarie',      'Cosmétiques naturels',65.00,  15),
  (5, 'Savon noir au ghassoul',          'Savons',              10.00,  60),
  (6, 'Huile essentielle de néroli',     'Huiles essentielles', 48.00,   0)
on conflict (id) do nothing;
