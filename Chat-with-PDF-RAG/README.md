# Chat with PDF 📄 (v2: full-stack RAG app)

Upload one or more PDFs, chat with them, and get answers **grounded only in your documents**, with file name and page-number citations.

**Stack:** React · FastAPI · PostgreSQL + SQLAlchemy · LangChain · FAISS · Gemini embeddings · Groq LLM · Pytest · Docker

```
React (Vite)  ──REST/JWT──►  FastAPI  ──►  RAG pipeline  ──►  Groq LLM
 upload, chat,                routers,       extract → chunk →
 history, sources             auth, DB       embed → FAISS search
                                 │
                            PostgreSQL (users, documents, chats, messages)
                            + one FAISS index per PDF on disk
```

## Features
- Multi-PDF upload, cleaning, chunking with page metadata
- Per-PDF persisted FAISS indexes; questions search across all PDFs selected for a chat
- Strict grounding: answers only from retrieved context, otherwise “I couldn’t find that in the provided PDFs.”
- Source citations (file + page) with snippet preview
- Conversation memory: follow-ups (“how long was it?”) are rewritten into standalone questions before retrieval
- JWT auth; every document and chat is private to its owner
- Chat history stored in PostgreSQL
- Error handling: invalid/corrupt/scanned PDFs, size limit, LLM/embedding failures → clear 4xx/502 responses
- 23 pytest tests (no API keys needed), Docker, docker-compose, CI workflow

## Run with Docker (recommended)
```bash
cp .env.example .env        # add GOOGLE_API_KEY, GROQ_API_KEY, SECRET_KEY
docker compose up --build
```
- App: http://localhost:5173  ·  API docs: http://localhost:8000/docs

## Run locally without Docker
```bash
# backend (SQLite by default)
cd backend
python -m venv venv && source venv/bin/activate     # Windows: venv\Scripts\activate
pip install -r requirements-dev.txt
cp .env.example .env                                  # add your keys
uvicorn app.main:app --reload

# frontend (new terminal)
cd frontend
npm install
npm run dev                                           # http://localhost:5173
```
No keys yet? Set `EMBEDDING_PROVIDER=hash` in `backend/.env` to index PDFs fully offline (the LLM still needs a Groq key to answer).

## Tests
```bash
cd backend && pytest -q
```
Tests use a temp SQLite DB, offline hashing embeddings and a fake LLM, so they are fast and free.

## API
| Method | Path | Purpose |
|---|---|---|
| POST | `/auth/register`, `/auth/login` | create account, get JWT |
| GET | `/auth/me` | current user |
| POST | `/documents` | upload + index a PDF |
| GET / DELETE | `/documents`, `/documents/{id}` | list / delete (also removes its index) |
| POST | `/chats` | new chat over selected documents |
| GET / DELETE | `/chats`, `/chats/{id}` | history / delete |
| POST | `/chats/{id}/ask` | ask a question, returns answer + sources |
| GET | `/health` | health check |

## Project structure
```
backend/app/
  main.py            app, CORS, logging middleware, error handlers
  core/              config (env), security (JWT, password hashing), errors
  api/               auth, documents, chats routers + dependencies
  models.py          SQLAlchemy models   schemas.py   Pydantic schemas
  rag/               loader, chunker, embeddings, llm, prompts, service (pipeline)
backend/tests/       pytest suite
frontend/src/        React app (AuthForm, Sidebar, ChatPanel)
legacy_streamlit/    the original Streamlit version
```

## Design decisions (good interview answers)
- **One FAISS index per document, saved to disk.** Indexes survive restarts, deleting a PDF is just deleting a folder, and multi-PDF search merges results from the selected indexes by distance.
- **Grounding lives in the prompt and in the data flow.** A strict system prompt plus `temperature=0`. If the model answers “not found”, no sources are returned.
- **Citations come from retrieval metadata** (file + page stored on every chunk), not from trusting the LLM to cite correctly.
- **Follow-up handling = query rewriting.** The last few messages plus the new question go to the LLM, which returns a standalone question used for retrieval.
- **Dependency injection for the pipeline** (`get_rag_service`), so tests swap in fake embeddings and a fake LLM.
- **Known limitations / next steps:** processing is synchronous (a background job queue would suit large PDFs); scanned PDFs need OCR; add `MAX_DISTANCE` tuning, reranking and an evaluation set; use Alembic migrations instead of `create_all`; add refresh tokens and rate limiting.

## Deploying
Backend and Postgres both run as containers; any Docker host works (Render, Railway, Fly.io, a VPS). Set `SECRET_KEY`, `GOOGLE_API_KEY`, `GROQ_API_KEY`, `DATABASE_URL`, `CORS_ORIGINS` (your frontend URL) and mount a persistent disk at `/srv/data` for the FAISS indexes. Build the frontend with `VITE_API_URL` set to your backend URL.

## CI
Move `_move_to_repo_root/.github` to the root of your repo to run tests and the frontend build on every push.

## Legacy version
`legacy_streamlit/` holds the original single-file Streamlit app. If your live Streamlit Cloud demo points at `chat_with_pdf/streamlit_app.py`, change its main file path to `chat_with_pdf/legacy_streamlit/streamlit_app.py`.
