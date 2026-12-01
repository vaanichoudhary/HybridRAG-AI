# AskMyNotes — Hybrid RAG Chatbot

A Retrieval-Augmented Generation chatbot: upload PDF/TXT/CSV documents and ask questions
grounded in their content. Multi-user with real authentication, streamed LLM answers, and
a vector index that survives restarts.

**Live demo:** _add your deployed URL here once Render + Vercel are live_

---

## Architecture

```
Next.js (Vercel)                FastAPI (Render)                  Neon Postgres
─────────────────                ────────────────                  ─────────────
Login / Signup  ───JWT──────────▶ /auth/signup, /auth/login  ───▶  users table
Upload document ───Bearer───────▶ /upload                    ───▶  documents table (metadata)
                                      │                             + pgvector embeddings
                                      ▼                             (per-user collection)
                                 split → embed (MiniLM) → PGVector.add_documents
Ask a question  ───Bearer───────▶ /ask (streamed)          ◀───   hybrid search (vector + BM25)
                                      │                             → rerank (cross-encoder)
                                      ▼                             → Groq LLM (streamed)
                                 text/plain chunked response
```

Each user's documents live in their own Postgres collection (`user_<id>`), so one person's
uploads are never used to answer another person's questions.

### Why Neon + pgvector instead of local Chroma

The original version used Chroma persisted to a local folder. Free-tier hosts (Render, Fly,
Railway, HF Spaces) generally have ephemeral disks — that index would vanish on every
restart/redeploy. Swapping to Neon Postgres with the `pgvector` extension means the vector
index is durable across deploys, restarts, and scale-to-zero, for free.

---

## Tech stack

**Backend:** FastAPI, LangChain (+ `langchain-groq`, `langchain-postgres`), SQLAlchemy,
Alembic, Groq (`llama-3.3-70b-versatile`), HuggingFace `all-MiniLM-L6-v2` embeddings,
`cross-encoder/ms-marco-MiniLM-L-6-v2` reranker, `rank_bm25`, JWT auth (PyJWT + bcrypt),
`slowapi` rate limiting.

**Frontend:** Next.js (App Router), React, Tailwind CSS. Streams the answer token-by-token
via `fetch` + `ReadableStream`.

**Data:** Neon Postgres (pgvector for embeddings, plain tables for users/documents).

---

## Local development

### Backend

```bash
cd rag-backend
python -m venv venv
venv\Scripts\activate        # Windows
# source venv/bin/activate   # Mac/Linux

pip install -r requirements.txt

cp .env.example .env         # fill in GROQ_API_KEY, DATABASE_URL, JWT_SECRET_KEY
alembic upgrade head         # creates the users/documents tables
uvicorn app.main:app --reload
```

Backend runs at `http://localhost:8000`. Swagger docs at `/docs`.

### Frontend

```bash
cd rag-frontend
npm install
cp .env.local.example .env.local   # NEXT_PUBLIC_API_URL=http://localhost:8000
npm run dev
```

Frontend runs at `http://localhost:3000`.

---

## Environment variables

### Backend (`rag-backend/.env`)

| Variable | Where to get it | Notes |
|---|---|---|
| `GROQ_API_KEY` | [console.groq.com/keys](https://console.groq.com/keys) (free) | Rotate immediately if a key was ever committed to git history |
| `DATABASE_URL` | Neon dashboard → connection string | Use the **pooled** connection string (`-pooler` in the hostname). Paste as the plain `postgresql://...` string Neon gives you — the app upgrades it to `postgresql+psycopg://...` automatically |
| `JWT_SECRET_KEY` | Generate: `python -c "import secrets; print(secrets.token_hex(32))"` | Keep this secret; rotating it logs out all users |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | — | Defaults to 1440 (24h) |
| `FRONTEND_ORIGINS` | — | Comma-separated allowed CORS origins, e.g. your Vercel URL |
| `MAX_UPLOAD_MB` | — | Defaults to 10 |

### Frontend (`rag-frontend/.env.local`)

| Variable | Notes |
|---|---|
| `NEXT_PUBLIC_API_URL` | Base URL of the deployed backend, no trailing slash |

---

## Deploying

### 1. Neon (database)

1. Create a free project at [neon.tech](https://neon.tech).
2. In the SQL editor, run `CREATE EXTENSION IF NOT EXISTS vector;`.
3. Copy the **pooled** connection string — this becomes `DATABASE_URL`.

### 2. Render (backend)

1. New Web Service → connect this repo, root directory `rag-backend` (it has a `Dockerfile`
   and `render.yaml`).
2. Set environment variables in the Render dashboard: `GROQ_API_KEY`, `DATABASE_URL`,
   `JWT_SECRET_KEY`, `FRONTEND_ORIGINS` (set this once you know the Vercel URL).
3. Deploy. The container runs `alembic upgrade head` before starting `uvicorn`, so the
   database schema is created/updated automatically on every deploy.
4. Free tier spins down after ~15 minutes idle — the first request after that takes
   30-60s to wake up.

### 3. Vercel (frontend)

1. New Project → import this repo, root directory `rag-frontend`.
2. Set `NEXT_PUBLIC_API_URL` to the Render backend's public URL.
3. Deploy.
4. Go back to Render and set `FRONTEND_ORIGINS` to the Vercel URL, then redeploy the
   backend so CORS allows it.

---

## Known limitations (by design, not oversights)

- **BM25 keyword search is in-memory and LRU-bounded** (`MAX_CACHED_USERS` in
  `rag_service.py`). Vector search is always correct and durable (it lives in Neon); the
  keyword half of hybrid search rebuilds empty for a user after a backend restart or after
  being evicted from the in-memory cache, until they upload again.
- **Upload validation is extension-based**, not content-sniffed. Fine for a personal/demo
  project; a hardened production system would also check magic bytes before handing files
  to the PDF/CSV parsers.
- **Raw uploaded files are deleted immediately after ingestion** — only the embeddings
  (in Neon) and the filename/metadata (in the `documents` table) persist. This keeps the
  backend's ephemeral disk usage bounded.

---

## API summary

| Method | Path | Auth | Description |
|---|---|---|---|
| POST | `/auth/signup` | — | Create an account, returns a JWT |
| POST | `/auth/login` | — | Returns a JWT |
| POST | `/upload` | Bearer | Upload a `.txt`/`.pdf`/`.csv`, ingest into the caller's vector collection |
| POST | `/ask` | Bearer | Streams the answer (`text/plain`, chunked) |
| GET | `/documents` | Bearer | List the caller's previously uploaded documents |
| GET | `/health` | — | Liveness check for Render |

---

## License

MIT.
