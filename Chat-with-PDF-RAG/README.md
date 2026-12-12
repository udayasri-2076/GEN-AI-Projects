# Chat with PDF 📄

**AI-Powered PDF Question Answering (RAG)**

A full-stack app that lets you chat with your PDFs. Upload one or more PDFs, tick the ones you want, and ask questions in plain language. Answers are generated from the retrieved passages and come with page-level citations, so you can see exactly where each answer came from.

## 🚀 Live Demo
[Click here to view the live app](https://chat-with-pdf-frontend-lilac.vercel.app)

You can sign up, or use **Try demo (no sign-up)** on the login page. The backend runs on a free plan, so the first request after a while can take 30-60 seconds to wake up.

## 🎬 Demo Video

https://drive.google.com/file/d/1ozJOaTCCYlZW7tqzgF0kw08XQbAB-H18/view?usp=sharing

https://github.com/user-attachments/assets/4d2826ac-cf72-4060-88d1-5db365a79cfe



Watch the demo above to see the full workflow: sign in with **Try demo**, upload three interview cheat sheets (DBMS, Computer Networks, SQL), and ask questions such as ACID properties, TCP vs UDP, and DELETE vs DROP vs TRUNCATE.

## 📸 Screenshots
**Chat view:** answer with citation chips showing the source file and page

![Chat view](chat.png)

**Login screen:** sign in, sign up, or try the demo

![Login screen](login.png)

## 🛠️ Tech Stack
- **React (Vite)** - frontend with login, multi-PDF upload and chat
- **FastAPI** - backend API for authentication, uploads and chat
- **LangChain + FAISS** - chunking, embeddings and retrieval over the selected PDFs
- **Google Gemini embeddings + Groq LLM** - embeds the text and generates answers
- **PostgreSQL** - stores users, documents and chat history
- **JWT** - token-based authentication
- **Docker + Vercel + Render** - containers and deployment (frontend on Vercel, backend on Render)
- **pytest** - tests

## 📁 Project Structure
- `backend/app/` - FastAPI application (API routes, authentication, RAG pipeline)
- `backend/tests/` - pytest tests
- `backend/Dockerfile` - backend container image
- `backend/requirements.txt`, `backend/requirements-dev.txt` - dependencies
- `frontend/` - React (Vite) app
- `docker-compose.yml` - runs the whole stack with Docker

## ⚙️ How it works
```mermaid
flowchart LR
    A[Upload PDFs] --> B[FastAPI backend]
    B --> C[Extract text page by page]
    C --> D[Split into chunks with file name and page number]
    D --> E[Create embeddings]
    E --> F[(FAISS index)]
    G[Ask a question] --> H[Retrieve relevant chunks from selected PDFs]
    F --> H
    H --> I[LLM generates answer from the context]
    I --> J[Answer with citations]
    B <--> K[(PostgreSQL: users, documents, chats)]
```

1. I sign in (or use Try demo) and upload one or more PDFs
2. The backend extracts the text page by page and splits it into overlapping chunks that keep the file name and page number
3. The chunks are converted into embeddings and stored in a FAISS index
4. I tick the PDFs I want and start a new chat
5. For each question, the most relevant chunks from the selected PDFs are retrieved
6. The LLM writes the answer from that context
7. The answer appears with citation chips showing the source file and page number

## 🏃 Run Locally
```bash
# Backend
cd backend
pip install -r requirements-dev.txt
cp .env.example .env
uvicorn app.main:app --reload
pytest

# Frontend (in a new terminal)
cd frontend
npm install
npm run dev
```

Or run everything with Docker:
```bash
docker compose up --build
```

## 🔑 Environment Variables
Create a `.env` file in `backend/` with:
```
DATABASE_URL=your_postgres_url
GEMINI_API_KEY=your_key
GROQ_API_KEY=your_key
JWT_SECRET=your_secret
CORS_ORIGINS=http://localhost:5173,https://your-frontend.vercel.app
```

Create a `.env` file in `frontend/` with:
```
VITE_API_URL=http://localhost:8000
```
