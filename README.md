# Avatar Backend

The core backend of **AI Avatar**, a multi-tenant SaaS platform where businesses (restaurants, hotels, clinics and more) deploy interactive AI avatars on kiosks and apps. It manages businesses, admins and knowledge bases, configures each business's HeyGen avatar, and serves as the **pgvector store** that the [Avatar-AI](https://github.com/Bassanthossamxx/Avatar-AI) service uses for RAG.

## Features

- **Multi-tenant businesses:** bilingual (EN/AR) business profiles, logos, end clients and payment records, with every resource scoped to its business.
- **Role-based access:** a platform superuser manages everything; business admins (with a per-business admin limit) log in with JWT and only access their own business's data.
- **Knowledge base:** bilingual question templates, per-business answers and uploaded documents that the AI service turns into embeddings.
- **Vector store (pgvector):** `insert` and `query` endpoints store 1536-dimension OpenAI embeddings per business and return the top-k most similar chunks.
- **Avatar configuration:** HeyGen avatars and voices, one LiveAvatar context per business, and a per-business avatar config used by the kiosk app.
- **API documentation:** OpenAPI schema with Swagger UI and ReDoc (drf-spectacular), plus integration docs in `docs/`.
- **Deployment:** Dockerized with Gunicorn and WhiteNoise, auto-deployed to DigitalOcean App Platform on every push to `main`, with a `/health/` endpoint.

## Tech stack

Python · Django 5 · Django REST Framework · SimpleJWT · PostgreSQL + pgvector · drf-spectacular · Docker · Gunicorn · DigitalOcean

## Architecture

```
Dashboard (superuser / business admins) ─┐
Kiosk / Flutter app ─────────────────────┼──► Avatar Backend (Django REST)
Avatar-AI service (FastAPI) ─────────────┘        │
                                                  ▼
                                    PostgreSQL + pgvector
```

## Apps

| App | Responsibility |
|---|---|
| `core` | Superuser auth: login, logout, profile, password change |
| `business` | Businesses (tenants), logos, clients, payments |
| `admins` | Business admins, admin login/logout, admin management |
| `knowledge` | Question templates, answers, documents |
| `vectors` | Embedding insert and similarity query |
| `avatar` | HeyGen avatars, LiveAvatar contexts, per-business avatar config |

## Main endpoints

| Area | Endpoints |
|---|---|
| Auth | `POST /api/superuser/login/` · `POST /api/admin/login/` |
| Businesses | `/api/dashboard/business/` · `/api/dashboard/clients/` · `/api/dashboard/business/payments/` |
| Admins | `/api/dashboard/admins/` · `/api/dashboard/admin/create/` |
| Knowledge | `/api/dashboard/knowledge/questions/` · `answers/` · `documents/` |
| Vectors | `POST /ai/vectors/insert/` · `POST /ai/vectors/query/` |
| Avatars | `/ai/avatars/` · `/ai/contexts/` · `/api/dashboard/avatar/config/` |

Full interactive docs: `/api/docs/` (Swagger) and `/api/redoc/`.

## Getting started

```bash
git clone https://github.com/Bassanthossamxx/Avatar-Backend.git
cd Avatar-Backend
cp .env.example .env     # set DATABASE_URL and SECRET_KEY
```

The database must have the `vector` extension enabled. Without `DATABASE_URL`, the app falls back to SQLite, which is fine for exploring the non-vector APIs.

**Run with Docker**

```bash
docker compose up --build
```

**Or locally**

```bash
python -m venv venv && source venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Then open http://localhost:8000/api/docs/.

## Example: vector query

```bash
curl -X POST http://localhost:8000/ai/vectors/query/ \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{"business_id": 26, "query_vector": [0.012, -0.034, ...], "top_k": 3}'
```

## Docs

See the [`docs/`](docs/) folder for the ERD, API documentation for the dashboard, knowledge base and vector APIs, and the AI context and avatar flow.
