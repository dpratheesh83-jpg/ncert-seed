# Vinaval AI

NCERT-aligned **original summaries** for the Vinaval AI NEET/JEE app. In this seed workspace, retrieval uses local TF-IDF vectors and cosine similarity for a working demo. The optional `--upsert` path writes the same chunks through Vinaval AI's vector-store interface so the main app can use its configured Chroma/Pinecone backend. Collection IDs follow the app convention: lowercase `neet_physics_en`, `jee_mathematics_ta`, etc.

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

## Test

```sh
cd backend
pytest
```

## API

- `GET /api/v1/catalog` — supported exams and subjects, plus enabled languages.
- `GET /api/v1/topics?exam=NEET&subject=Physics&language=en` — distinct topics found in seed metadata.
- `POST /api/v1/answers` — JSON `{ "exam":"NEET", "subject":"Physics", "language":"en", "question":"..." }`. Returns `answer`, `grounded`, `topic`, and source chunks (IDs, content, retrieval score). No matching content means `grounded: false` and an explicit no-match answer.

English (`en`) and Tamil (`ta`) seed collections use the full app's lowercase namespace convention: `{exam}_{subject}_{lang}` (e.g. `neet_physics_ta`). The current frontend language selector routes topic browsing and questions to matching per-language collections. NEET subjects are Physics, Chemistry, Biology; JEE subjects are Physics, Chemistry, Mathematics. Tamil retrieval tokenizes Unicode words, including Tamil script.

## Content and collection naming

The canonical naming function is `backend/app/services/collections.py`, shared by the loader validation and API retrieval. Chunks are one JSON object per line in `backend/data/chunks.jsonl`, with required non-empty `chunk_id`, `collection`, `topic`, and `content` fields. Each chunk should be a concise, independently written summary (not copied textbook text), checked against the intended NCERT source/edition, and assigned a stable unique ID. Add rows and run `python scripts/seed_ncert.py` to validate. When this seed file is placed in the full Vinaval AI backend (which provides `app.core.vector_store`), run `python scripts/seed_ncert.py --upsert` for idempotent writes to its Chroma/Pinecone adapter. `VINAVAL_DATA_PATH` can point to another JSONL file; `VINAVAL_MIN_RELEVANCE` adjusts the cosine similarity threshold (default `0.15`). Restart the API after changing the data file.

The seed currently contains 50 original-summary chunks across English and Tamil (25 per language), covering representative rather than exhaustive chapters. It is not full NCERT coverage; verify summaries against the intended NCERT edition before production. Authentication, progress tracking, and admin uploads are not implemented in this MVP.
