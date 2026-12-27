# Digital Banking Management System (DBMS) — FinBank Solutions

API REST bancaire développée avec **FastAPI**, sécurisée par **JWT**
(access + refresh tokens) et **RBAC** (CLIENT / GESTIONNAIRE / ADMIN),
avec protection **IDOR**, tests automatisés (unitaires + intégration),
assistant bancaire basé sur une API LLM externe, et conteneurisation
**Docker / Docker Compose** avec PostgreSQL.

Architecture modulaire, par module métier :

```
Router → Service (contrat abstrait) → ServiceImpl → Repository → SQLAlchemy
```

Modules : `auth`, `users`, `roles`, `accounts` (comptes),
`assignments` (affectations client ↔ gestionnaire), `transactions`,
`assistant`. Exceptions centralisées dans `app/core`
(401 = authentification, 403 = autorisation / utilisateur bloqué).

## Matrice d'autorisation (RBAC)

| Fonctionnalité | CLIENT | GESTIONNAIRE | ADMIN |
|---|:---:|:---:|:---:|
| Dépôt / retrait / virement (ses comptes) | ✅ | ❌ | ❌ |
| Consulter ses comptes et son historique | ✅ | supervision | supervision |
| Créer / bloquer / débloquer un compte | ❌ | ✅ | ❌ |
| Créer un client ou un gestionnaire | ❌ | ❌ | ✅ |
| Gérer les affectations | ❌ | lecture (les siennes) | ✅ |
| Gérer les rôles, lister les utilisateurs | ❌ | ❌ | ✅ |
| Bloquer / débloquer un utilisateur | ❌ | ✅ | ✅ |
| Assistant bancaire | ✅ | ✅ | ✅ |

En plus du RBAC, un client ne peut accéder qu'à **ses propres**
comptes, transactions et affectations (protection IDOR), et un
utilisateur **bloqué** ne peut ni se connecter, ni utiliser un token
déjà émis, ni le renouveler.

Routes publiques : `POST /auth/login`, `POST /auth/refresh`
(refresh token valide requis) et `GET /health`.
Toutes les autres routes exigent `Authorization: Bearer <access_token>`.

## Configuration

```bash
cp .env.example .env
# Édite .env : JWT_SECRET_KEY (32+ caractères), mots de passe,
# clé API LLM, compte ADMIN initial...
python -c "import secrets; print(secrets.token_hex(32))"  # pour JWT_SECRET_KEY
```

Aucun secret n'est codé en dur : JWT, base de données et LLM sont
lus depuis le `.env` (voir `.env.example`).

## Lancement avec Docker (recommandé)

```bash
docker compose up --build
```

- API : http://localhost:8000 — documentation Swagger : http://localhost:8000/docs
- PostgreSQL : port 5432, données persistées dans un volume Docker
- L'API attend que PostgreSQL soit prêt (healthcheck), applique les
  migrations Alembic, puis démarre.
- pgAdmin (optionnel) : `docker compose --profile tools up pgadmin`
  → http://localhost:5050

Créer les rôles et le premier compte ADMIN (une seule fois) :

```bash
docker compose exec api python scripts/seed.py
```

Puis connecte-toi avec `ADMIN_EMAIL` / `ADMIN_PASSWORD` du `.env`
via `POST /auth/login`, et crée clients et gestionnaires via
`POST /auth/?role_name=CLIENT` (ou `GESTIONNAIRE`) avec le token ADMIN.

## Lancement en local (sans Docker)

```bash
uv sync
uv run alembic upgrade head
uv run python scripts/seed.py
uv run uvicorn app.main:app --reload
```

Pense à adapter `DATABASE_URL` dans le `.env` (hôte `localhost`
au lieu de `db`).

## Tests et couverture

```bash
uv run pytest
uv run pytest --cov=app --cov-report=term-missing --cov-report=html
```

- **Tests unitaires** (`tests/unit/`) : services auth, avec `unittest.mock` pour isoler la logique
  métier (succès et échecs : mauvais mot de passe, token expiré,
  mauvais type de token, IDOR, plafonds, solde insuffisant...).
- **Tests d'intégration** (`tests/integration/`) : `TestClient` de
  FastAPI + SQLite en mémoire, codes HTTP et accès aux routes
  protégées vérifiés de bout en bout.
- **Couverture** : rapport HTML généré dans `htmlcov/index.html`.

## Assistant bancaire

`POST /assistant/ask` (et `/assistant/ask/stream`), accessible aux
trois rôles authentifiés. Le system prompt
(`app/modules/assistant/prompt.py`) limite l'assistant au domaine
bancaire ; le fournisseur, le modèle et les paramètres de génération
(`temperature`, `top_p`, `max_tokens`) sont configurés dans le `.env`.
Les erreurs du fournisseur sont traduites en 502/504.
