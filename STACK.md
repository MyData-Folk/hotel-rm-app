# Hotel RM App — Stack Technique v8.0

## Architecture Globale

```
┌─────────────────────────────────────────────────────────┐
│                    Frontend (Vue 3)                       │
│              frontend-app/ — Vite + Tailwind              │
├─────────────────────────────────────────────────────────┤
│                    API (FastAPI)                          │
│              app/ — Python 3.11, SQLModel                 │
├─────────────────────────────────────────────────────────┤
│                  Base de Donnees                          │
│           PostgreSQL 16 (prod) / SQLite (dev)            │
└─────────────────────────────────────────────────────────┘
```

## Backend — FastAPI

### Structure des modules

```
app/
├── __init__.py          # App factory (create_app)
├── config.py            # Variables d'environnement
├── auth.py              # Authentification API Key (HTTPBearer)
├── models.py            # Hotel, HotelConfig (SQLModel ORM)
├── schemas.py           # SimulateIn, AvailabilityRequest (Pydantic)
├── dependencies.py      # Engine DB + get_session
├── middleware.py        # CORS, Rate Limiting (slowapi), Error Handler
├── utils.py             # Validation hotel_id, decode, safe_int
├── routes/
│   ├── hotels.py        # CRUD hotels (auth requise)
│   ├── uploads.py       # Upload Excel/JSON (auth requise)
│   ├── data.py          # Lecture donnees/config/plans
│   ├── simulation.py    # Simulation tarifaire + disponibilite
│   └── export.py        # Export Excel
└── services/
    ├── parser.py        # Parsing Excel → structure JSON
    ├── simulator.py     # Moteur de simulation (logique metier pure)
    └── hotel_service.py # Acces donnees hotel (fichiers + DB)
```

### Securite implementee

| Mesure | Detail |
|--------|--------|
| Validation hotel_id | Regex `^[a-z0-9][a-z0-9_-]{2,63}$` — bloque path traversal |
| Authentification | API Key via header `Authorization: Bearer <key>` |
| Rate Limiting | 10 req/min sur endpoints mutants (slowapi) |
| CORS | Origines explicites, pas de wildcard |
| Limite upload | 10 MB max par fichier |
| Erreurs masquees | Messages generiques en reponse, details dans les logs |
| XSS (legacy) | DOMPurify sur les anciens frontends HTML |

### Configuration (variables d'environnement)

| Variable | Default | Description |
|----------|---------|-------------|
| `DATABASE_URL` | `sqlite:///local.db` | URL de connexion DB |
| `DATA_DIR` | `/app/data` | Repertoire stockage fichiers JSON |
| `API_KEY` | _(vide = auth desactivee)_ | Cle API pour endpoints proteges |
| `MAX_UPLOAD_SIZE` | `10485760` (10 MB) | Taille max upload |
| `LOG_LEVEL` | `INFO` | Niveau de log |
| `ALLOWED_ORIGINS` | Liste predefinies | Origines CORS autorisees |

### Migrations DB

Gerees par Alembic :
```bash
alembic upgrade head    # Appliquer les migrations
alembic revision --autogenerate -m "description"  # Nouvelle migration
```

## Frontend — Vue 3

### Stack

- **Vue 3** (Composition API)
- **Vite** (build tool)
- **Vue Router** (navigation SPA)
- **Tailwind CSS** (styling utility-first)

### Structure

```
frontend-app/
├── src/
│   ├── main.js
│   ├── App.vue
│   ├── views/
│   │   ├── SimulatorView.vue    # Simulation tarifaire
│   │   ├── AvailabilityView.vue # Verification disponibilite
│   │   └── AdminView.vue        # Gestion hotels + uploads
│   └── composables/
│       └── useApi.js            # Fetch centralise avec auth
├── vite.config.js
├── tailwind.config.js
└── .env.example                 # VITE_API_URL
```

### Configuration Frontend

| Variable | Description |
|----------|-------------|
| `VITE_API_URL` | URL de l'API backend (ex: `https://api.monhotel.com`) |

## Infrastructure

### Docker

- **Dockerfile** : Multi-stage build, Python 3.11.9-slim, user non-root (`appuser`), healthcheck integre
- **docker-compose.yml** : API + PostgreSQL 16 Alpine, volumes persistants

### CI/CD (GitHub Actions)

Pipeline `.github/workflows/ci.yml` :
1. **Lint** : `ruff check` + `ruff format --check`
2. **Test** : `pytest` avec SQLite en memoire
3. **Docker** : Build image (apres lint + tests OK)

## Dependances principales

| Package | Role |
|---------|------|
| fastapi | Framework web async |
| uvicorn | Serveur ASGI |
| sqlmodel | ORM (SQLAlchemy + Pydantic) |
| psycopg2-binary | Driver PostgreSQL |
| pandas + openpyxl | Parsing fichiers Excel |
| slowapi | Rate limiting |
| alembic | Migrations DB |
| python-multipart | Upload de fichiers |

## Endpoints API (resume)

| Methode | Route | Auth | Description |
|---------|-------|------|-------------|
| GET | `/` | Non | Status API |
| GET | `/health` | Non | Health check (+ etat DB) |
| POST | `/hotels` | Oui | Creer un hotel |
| GET | `/hotels` | Non | Lister tous les hotels |
| DELETE | `/hotels/{id}` | Oui | Supprimer un hotel |
| POST | `/upload/excel` | Oui | Upload planning Excel/CSV |
| POST | `/upload/config` | Oui | Upload config JSON |
| GET | `/data` | Non | Donnees planning d'un hotel |
| GET | `/config` | Non | Configuration d'un hotel |
| GET | `/plans/partner` | Non | Plans par partenaire |
| GET | `/files/status` | Non | Statut fichiers d'un hotel |
| POST | `/simulate` | Non | Simulation tarifaire |
| POST | `/availability` | Non | Verification disponibilite |
| POST | `/export/excel` | Non | Export resultats Excel |
