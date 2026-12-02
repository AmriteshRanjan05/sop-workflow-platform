<div align="center">

# SOP Workflow Platform

<p align="center">
  <img src="assets/hero-banner.jpg" alt="SOP Workflow Platform — document to validated workflow" width="100%" />
</p>

### Turn standard operating procedures into structured, reviewable workflows.

Upload a `.txt` or text-based `.pdf` SOP, extract its process steps with an LLM-powered pipeline, validate the structure, and review the resulting workflow from a simple web interface.

<p>
  <img src="https://img.shields.io/badge/Python-3.11%2B-3776AB?logo=python&logoColor=white" alt="Python 3.11+" />
  <img src="https://img.shields.io/badge/FastAPI-API-009688?logo=fastapi&logoColor=white" alt="FastAPI" />
  <img src="https://img.shields.io/badge/LangGraph-Orchestration-1C3C3C" alt="LangGraph" />
  <img src="https://img.shields.io/badge/Pydantic-Validation-E92063?logo=pydantic&logoColor=white" alt="Pydantic" />
  <img src="https://img.shields.io/badge/Next.js-14-black?logo=next.js&logoColor=white" alt="Next.js 14" />
  <img src="https://img.shields.io/badge/TypeScript-5.5-3178C6?logo=typescript&logoColor=white" alt="TypeScript" />
</p>

</div>

---

## Overview

Standard operating procedures often describe business processes in lengthy, unstructured documents. This project converts those instructions into a consistent process model that is easier to inspect, validate, and review.

The extraction pipeline uses **LangGraph** to coordinate document reading, structured extraction, and validation. **Pydantic** enforces the output schema, while **FastAPI** exposes the workflow through a REST API. A **Next.js** interface lets a reviewer upload a document and inspect the generated steps.

## Architecture

<p align="center">
  <img src="assets/architecture.svg" alt="End-to-end SOP Workflow Platform architecture" width="100%" />
</p>

The request moves from the Next.js upload interface through FastAPI, document parsing, LangGraph extraction, and Pydantic validation. Validated records are persisted with SQLAlchemy and returned to the reviewer interface for human approval or rejection.

## Features

- **Document ingestion** — accepts UTF-8 `.txt` files and text-based `.pdf` files.
- **Graph-based extraction** — coordinates the read, extract, and validate stages using LangGraph.
- **Structured process output** — captures a process name, ordered steps, responsible roles, dependencies, and a confidence indicator.
- **Schema and dependency checks** — validates required fields, unique step IDs, and references to existing dependency IDs.
- **Persistent records** — uses SQLAlchemy with SQLite for a lightweight local setup and PostgreSQL in the supplied Docker Compose configuration.
- **Workflow review** — exposes endpoints to retrieve process records and mark them as pending, approved, or rejected.
- **Evaluation harness** — includes five sample SOPs, expected outputs, and a field-level accuracy evaluator that can be populated with captured model predictions.

> **Note:** The confidence score is an LLM-generated indicator of document clarity and extraction completeness. It is not a calibrated probability or a guarantee of correctness. Human review is important before using an extracted process operationally.

## Technology stack

| Area | Technologies |
|---|---|
| Frontend | Next.js 14, React 18, TypeScript |
| Backend | Python 3.11+, FastAPI, Uvicorn |
| LLM workflow | LangGraph, LangChain OpenAI integration |
| Data validation | Pydantic |
| Persistence | SQLAlchemy, SQLite, PostgreSQL |
| PDF parsing | PyMuPDF |
| Testing | pytest |
| Local infrastructure | Docker Compose |

## Project structure

```text
sop-workflow-platform/
├── backend/
│   ├── app/
│   │   ├── config.py             # Environment-based settings
│   │   ├── database.py           # SQLAlchemy engine and session
│   │   ├── document_reader.py    # TXT and text-based PDF parsing
│   │   ├── extraction_graph.py   # LangGraph read/extract/validate flow
│   │   ├── main.py               # FastAPI routes
│   │   ├── models.py             # Database models
│   │   └── schemas.py             # Pydantic request/response schemas
│   ├── data/
│   │   ├── evaluation_cases.json
│   │   └── sample_sops/           # Five example SOP documents
│   ├── tests/
│   ├── evaluate.py
│   ├── requirements.txt
│   └── .env.example
├── frontend/
│   ├── app/
│   │   ├── globals.css
│   │   ├── layout.tsx
│   │   └── page.tsx
│   ├── package.json
│   └── .env.example
├── docker-compose.yml
└── README.md
```

## Getting started

### Prerequisites

- Python 3.11 or newer
- Node.js 20 or newer and npm
- An OpenAI API key for live extraction
- Docker Desktop (optional; required only for the PostgreSQL Compose setup)

### 1. Start the backend with SQLite

From the repository root:

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

Open `backend/.env` and set your key. For a local SQLite database, set:

```env
OPENAI_API_KEY=your_openai_api_key
OPENAI_MODEL=gpt-4o-mini
DATABASE_URL=sqlite:///./sop_workflow.db
CORS_ORIGINS=http://localhost:3000
MAX_UPLOAD_MB=10
```

Start the API:

```bash
uvicorn app.main:app --reload --port 8001
```

The API and interactive documentation will be available at:

- API: `http://localhost:8001`
- Swagger UI: `http://localhost:8001/docs`
- Health check: `http://localhost:8001/health`

### 2. Start the frontend

Open a second terminal at the repository root:

```bash
cd frontend
npm install
cp .env.example .env.local
npm run dev
```

The frontend expects the API at `http://localhost:8001` by default. Open `http://localhost:3000` in your browser.

### 3. Optional: run the API with PostgreSQL using Docker Compose

From the repository root, create the backend environment file and add your OpenAI key:

```bash
cp backend/.env.example backend/.env
```

Then start the database and API:

```bash
docker compose up --build
```

The API is exposed on port `8001`; PostgreSQL is exposed on port `5433` for local database clients. Start the Next.js frontend separately using step 2.

The credentials in `docker-compose.yml` are development defaults. Replace them and use a proper secrets-management approach before deploying this stack beyond a local environment.

## API reference

The FastAPI application exposes the following routes:

| Method | Endpoint | Purpose |
|---|---|---|
| `GET` | `/health` | Check API status |
| `POST` | `/extract_process` | Upload an SOP and extract its process model (`multipart/form-data`, field: `file`) |
| `GET` | `/processes` | List recent process records |
| `GET` | `/processes/{record_id}` | Retrieve one extracted process |
| `PATCH` | `/processes/{record_id}/review` | Update review status and optionally submit an edited process model |

### Example process model

```json
{
  "process_name": "Purchase Request",
  "steps": [
    {
      "step_id": "S1",
      "action": "Submit a purchase request",
      "role": "Employee",
      "dependencies": []
    },
    {
      "step_id": "S2",
      "action": "Review the submitted request",
      "role": "Manager",
      "dependencies": ["S1"]
    }
  ],
  "confidence_score": 0.91
}
```

*Illustrative schema example only; the values above are not a measured result from a live model run.*

## Evaluation

The evaluation harness compares nested fields in a predicted process JSON against the expected JSON fixtures and reports a **Field Accuracy Score**.

```bash
cd backend
python evaluate.py
```

The five sample cases currently contain expected outputs and empty `predicted` placeholders. Add real outputs captured from `/extract_process` to those fixtures before interpreting the score as model performance. The evaluator is a transparent baseline, not a substitute for domain-expert review.

## Tests

Run the backend tests from the `backend/` directory:

```bash
cd backend
python -m pytest
```

## Current scope and next steps

This repository is a development project. Before exposing it to real users or production documents, consider adding:

- Authentication and role-based authorization for reviewer routes.
- Database migrations and a documented backup/retention policy.
- Rate limiting, structured logging, and upload malware scanning.
- OCR support for scanned PDFs (current PDF parsing requires extractable text).
- More comprehensive integration tests and evaluation using manually reviewed model outputs.

---

<div align="center">

**Built to make process documentation easier to structure, inspect, and improve.**

</div>
