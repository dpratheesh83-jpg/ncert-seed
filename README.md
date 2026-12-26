# Vinaval AI

A bilingual NCERT-aligned study companion inspired by Vinaval AI's exam/subject/language RAG architecture. Standalone mode uses local TF-IDF cosine retrieval; when integrated with the linked app's `app.core.vector_store`, `VINAVAL_RETRIEVAL_BACKEND=vinaval` uses its semantic collection query interface. Optional Gemini/Groq grounded generation is disabled by default and uses only retrieved chunks, with citation-ID validation and extractive fallback. Collection IDs follow the app convention: lowercase `neet_physics_en`, `jee_mathematics_ta`, etc.

## Requirements

- Python 3.10+
- Node.js 20+

## Run locally

In one terminal:

```sh
cd backend
python -m venv .venv
. .venv/bin/activate             # Windows: .venv\\Scripts\\activate
pip install -e '.[test]'
python scripts/seed_ncert.py     # validates the bundled summaries and collection names
uvicorn app.main:app --reload --port 8000
```

In another terminal:

```sh
cd frontend
npm install
npm run dev
```

Open the Vite URL printed in the terminal (normally http://localhost:5173). The Vite development server proxies `/api` calls to the backend at port 8000. API docs are available at http://localhost:8000/docs.

## Deployment

A Docker Compose deployment is included. Copy `.env.example` to `.env`, configure the port and retrieval threshold, then run:

```sh
docker compose config
docker compose up -d --build
docker compose ps
curl -fsS http://localhost:8080/api/v1/health
```

Nginx serves the frontend and proxies API traffic to FastAPI; only the frontend port is published. For public deployments, put HTTPS/TLS and appropriate access controls in front of it. See [docs/OPERATIONS.md](docs/OPERATIONS.md) for rollout, rollback, content validation, monitoring, and backup procedures.

## Test

Backend tests and seed validation:

```sh
cd backend
python scripts/seed_ncert.py
pytest
```

Frontend component tests and production build:

```sh
cd frontend
npm ci
npm test
npm run build
```

The CI workflow also validates the Compose configuration and runs a containerized frontend-to-backend smoke test.

## API

- `POST /api/v1/auth/register` and `POST /api/v1/auth/login` — create an account or return a signed bearer token (passwords are PBKDF2-hashed).
- `GET /api/v1/auth/me` — current account; requires `Authorization: Bearer <token>`.
- `GET /api/v1/progress` — the authenticated user's question and grounded-answer counts, topic counts, and recent activity. Answer requests are tracked only when authenticated.
- `POST /api/v1/admin/chunks` — add up to 100 validated chunks; requires an authenticated admin. Admin emails are reserved from public registration and must be provisioned offline with `docker compose exec api python scripts/create_admin.py` after setting `VINAVAL_ADMIN_EMAILS`.
- `GET /api/v1/catalog` — supported exams and subjects, plus enabled languages.
- `GET /api/v1/topics?exam=NEET&subject=Physics&language=en` — distinct topics found in seed metadata.
- `POST /api/v1/answers` — JSON `{ "exam":"NEET", "subject":"Physics", "language":"en", "question":"..." }`. Returns `answer`, `grounded`, `topic`, and source chunks (IDs, content, retrieval score). No matching content means `grounded: false` and an explicit no-match answer.

English (`en`) and Tamil (`ta`) seed collections use the full app's lowercase namespace convention: `{exam}_{subject}_{lang}` (e.g. `neet_physics_ta`). For integrated semantic retrieval, set `VINAVAL_RETRIEVAL_BACKEND=vinaval`; the process must be running in an environment with the linked app's `app.core.vector_store` module and credentials/configuration. Use `VINAVAL_VECTOR_SCORE_MODE=distance` for distance values (score = 1 − distance) or `similarity` for similarity scores. Optional generation supports `VINAVAL_LLM_PROVIDER=gemini|groq` with `VINAVAL_LLM_API_KEY` and optional model name; without a configured provider, the app returns retrieved source text. Provider errors or missing/unknown citations also fall back to source text. No-match remains explicit; there is no general-knowledge fallback. The current frontend language selector routes topic browsing and questions to matching per-language collections. NEET subjects are Physics, Chemistry, Biology; JEE subjects are Physics, Chemistry, Mathematics. Tamil retrieval tokenizes Unicode words, including Tamil script.

## Content and collection naming

The canonical naming function is `backend/app/services/collections.py`, shared by the loader validation and API retrieval. Chunks are one JSON object per line in `backend/data/chunks.jsonl`, with required non-empty `chunk_id`, `collection`, `topic`, and `content` fields. Each chunk should be a concise, independently written summary (not copied textbook text), checked against the intended NCERT source/edition, and assigned a stable unique ID. Add rows and run `python scripts/seed_ncert.py` to validate. When this seed file is placed in the full Vinaval AI backend (which provides `app.core.vector_store`), run `python scripts/seed_ncert.py --upsert` for idempotent writes to its Chroma/Pinecone adapter. `VINAVAL_DATA_PATH` can point to another JSONL file; `VINAVAL_MIN_RELEVANCE` adjusts the cosine similarity threshold (default `0.15`). Restart the API after changing the data file.

The seed currently contains 50 original-summary chunks across English and Tamil (25 per language), covering representative rather than exhaustive chapters. It is not full NCERT coverage; verify summaries against the intended NCERT edition before production. Authentication, progress tracking, and admin uploads are implemented as starter features, but require rate limiting, account recovery/deletion, a formal privacy policy, stronger abuse controls, and security review before public launch. Configure a unique `VINAVAL_JWT_SECRET` and comma-separated `VINAVAL_ADMIN_EMAILS`; never use the example secret in a deployed environment. Account question history is stored in SQLite and there is currently no self-service deletion endpoint.
