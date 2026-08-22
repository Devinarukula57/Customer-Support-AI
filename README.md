# SupportAI – Customer Support AI Employee

SupportAI is a customer-support assistant for the fictional SaaS company CloudDesk. It classifies incoming questions, retrieves relevant support documentation, produces grounded answers, escalates uncertain requests, and stores ticket activity for a clear support-operations demo.

For an interview or voice-over walkthrough, see [PROJECT_PRESENTATION_SCRIPT.md](PROJECT_PRESENTATION_SCRIPT.md).

> This project uses synthetic CloudDesk support data and is built as an assessment demonstration.

## Problem and solution

Support teams need fast, consistent answers for repeat questions without allowing an AI system to invent policy or account details. SupportAI combines classification, retrieval, confidence checks, and human escalation. Questions outside the documented support scope are stored as escalated tickets instead of receiving a speculative answer.

## Features

- React/Vite responsive support chat dashboard
- Billing, technical, account-access, and out-of-scope classification
- LangChain document loading and chunking
- FAISS vector retrieval with Sentence Transformers embeddings when available
- Local keyword retrieval fallback for offline development
- Provider abstraction for local responses or OpenAI
- Configurable confidence threshold
- SQLite conversation storage through SQLAlchemy
- Stats and recent-conversation APIs
- Escalation reason and source visibility in the UI
- Automated backend test scenarios

## Architecture

```mermaid
flowchart LR
    Customer --> React[React chat UI]
    React --> API[FastAPI API]
    API --> Classifier[Structured classifier]
    API --> RAG[LangChain RAG service]
    RAG --> FAISS[FAISS vector store]
    FAISS --> KB[CloudDesk Markdown KB]
    Classifier --> Decision{Confidence + context}
    RAG --> Decision
    Decision -->|resolved| LLM[LLM provider / grounded fallback]
    Decision -->|escalated| Human[Human support queue]
    API --> SQLite[(SQLite conversations)]
```

## Tech stack

- Frontend: React, Vite, JavaScript, CSS, Fetch API
- Backend: Python, FastAPI, Pydantic, Uvicorn
- AI: provider abstraction with optional OpenAI structured JSON classification and grounded answer generation
- RAG: LangChain, FAISS, Sentence Transformers
- Database: SQLite and SQLAlchemy
- Tests: Pytest and FastAPI TestClient

## Project structure

```text
backend/
  app/
    main.py
    config.py
    routes/             # stats and conversations
    services/           # classifier, RAG, LLM, orchestration
    database/           # SQLAlchemy engine and model
    schemas/
  knowledge_base/      # synthetic CloudDesk Markdown
  scripts/initialize_rag.py
  tests/
frontend/
  src/App.jsx
  src/services/api.js
  src/App.css
```

## How RAG works

At startup or first query, the RAG service loads Markdown files from `backend/knowledge_base/`, splits them into overlapping chunks, embeds those chunks, and builds one reusable FAISS index. Each question retrieves the most relevant chunks and passes their text to the LLM provider. If embedding/model assets are unavailable, a local keyword retriever keeps the application usable for demonstrations.

## Classification and escalation

The classifier accepts only `billing`, `technical`, `account_access`, or `out_of_scope`. With `LLM_PROVIDER=openai`, classification requests JSON output and validates the result. Local keyword classification is used without a key. A request is resolved only when its confidence is at least `CONFIDENCE_THRESHOLD` and retrieval returns context. Otherwise, the answer is withheld and the ticket is escalated with a reason.

## API endpoints

- `GET /api/health` – service health
- `POST /api/chat` – classify, retrieve, answer/escalate, and store a conversation
- `GET /api/stats` – total, resolved, escalated, and category counts
- `GET /api/conversations?limit=50` – recent stored conversations

Example request:

```json
{ "message": "I forgot my password" }
```

## Environment variables

Copy `backend/.env.example` to `backend/.env` and adjust values as needed. Never commit `.env` or API keys.

- `LLM_PROVIDER`: `local` or `openai` (default: `local`)
- `OPENAI_API_KEY`: optional provider key
- `OPENAI_MODEL`: OpenAI model name
- `CONFIDENCE_THRESHOLD`: resolution threshold, default `0.70`
- `RAG_TOP_K`: retrieved chunk count, default `3`
- `EMBEDDING_MODEL`: Sentence Transformers model name
- `DATABASE_URL`: default `sqlite:///./support_ai.db`

## Installation and running

### Backend

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python -m scripts.initialize_rag
uvicorn app.main:app --reload --port 8000
```

The embedding model may download on first RAG initialization. For a quick offline start, the service automatically uses its local fallback if that model cannot be loaded.

### Frontend

In a second terminal:

```powershell
cd frontend
npm install
npm run dev
```

Open `http://localhost:5173`.

## Tests

```powershell
cd backend
.\.venv\Scripts\Activate.ps1
$env:PYTHONPATH = "."
pytest -q
```

Covered scenarios include password reset, duplicate billing, blank-screen troubleshooting, enterprise-contract escalation, quantum-computing escalation, persistence, stats, and invalid input.

## Screenshots

Add assessment screenshots here after running the frontend locally.

## Known limitations

- The local fallback is deterministic and not a generative LLM.
- OpenAI requires a valid key, network access, and model availability.
- SQLite is suitable for this MVP, not a high-volume production deployment.
- No authenticated customer identity or real human-agent notification channel is implemented.
- Embedding model downloads require network access on first use.

## Future improvements

- Add authentication and tenant isolation
- Add agent queue assignment and audit events
- Add streaming responses and feedback capture
- Add evaluation datasets and retrieval-quality metrics
- Move production persistence to PostgreSQL
- Add observability, rate limiting, and deployment configuration
