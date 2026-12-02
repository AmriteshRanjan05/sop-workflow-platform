# SOP Workflow Platform

A full-stack evolution of the Business Process Extraction Agent. It reads `.txt` and text-based `.pdf` SOPs, uses a LangGraph read → extract → validate pipeline, validates output with Pydantic, persists results in PostgreSQL, and exposes reviewer endpoints.

## Prerequisites

- Python 3.11+
- Node.js 20+
- OpenAI API key for LLM extraction
- Optional: Docker Desktop

## Run backend locally

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
# Edit .env and set OPENAI_API_KEY. For local SQLite, keep DATABASE_URL=sqlite:///./sop_workflow.db.
uvicorn app.main:app --reload --port 8001
```

Open `http://localhost:8001/docs` for interactive API documentation.

## Run the frontend

```bash
cd frontend
npm install
cp .env.example .env.local
npm run dev
```

The frontend expects `NEXT_PUBLIC_API_URL=http://localhost:8001`.

## Main API

- `GET /health`
- `POST /extract_process` (multipart field: `file`)
- `GET /processes`
- `GET /processes/{id}`
- `PATCH /processes/{id}/review` (review status: pending/approved/rejected; optional edited process)

## Evaluate

`python evaluate.py` currently runs five ground-truth fixtures. Their `predicted` values are empty placeholders by design; replace them with captured model outputs before interpreting the score. This avoids publishing a misleading benchmark score.

## Tests

```bash
python -m pytest
```

## Notes before public deployment

Add Alembic migrations, rate limiting, authentication/authorization for reviewer routes, upload malware scanning, structured logs, and an explicit retention policy. A demo API key must never be committed to Git.
