<div align="center">

# SOP Workflow Platform

<p align="center">
  <img src="assets/hero-banner.jpg" alt="SOP Workflow Platform — document to validated workflow" width="100%" />
</p>

### Turn standard operating procedures into structured, reviewable workflows.

Upload a `.txt` or text-based `.pdf` SOP, extract its process steps with a local LLM pipeline, validate the structure, and review the resulting workflow from a simple web interface.

<p>
  <img src="https://img.shields.io/badge/Python-3.11%2B-3776AB?logo=python&logoColor=white" alt="Python 3.11+" />
  <img src="https://img.shields.io/badge/FastAPI-API-009688?logo=fastapi&logoColor=white" alt="FastAPI" />
  <img src="https://img.shields.io/badge/LangGraph-Orchestration-1C3C3C" alt="LangGraph" />
  <img src="https://img.shields.io/badge/Ollama-Local%20LLM-black?logo=ollama&logoColor=white" alt="Ollama" />
  <img src="https://img.shields.io/badge/Pydantic-Validation-E92063?logo=pydantic&logoColor=white" alt="Pydantic" />
  <img src="https://img.shields.io/badge/Next.js-16-black?logo=next.js&logoColor=white" alt="Next.js 16" />
  <img src="https://img.shields.io/badge/React-19-149ECA?logo=react&logoColor=white" alt="React 19" />
</p>

</div>

---

## Overview

Standard operating procedures often describe business processes in lengthy, unstructured documents. This project converts those instructions into a consistent process model that is easier to inspect, validate, and review.

The extraction pipeline uses **LangGraph** to coordinate document reading, structured extraction, and validation. **Ollama** runs the language model locally; **Pydantic** enforces the output schema, **FastAPI** exposes the workflow through a REST API, and a **Next.js** interface lets reviewers inspect and review the generated steps.

## Architecture

<p align="center">
  <img src="assets/architecture.svg" alt="End-to-end SOP Workflow Platform architecture" width="100%" />
</p>

## Features

- **Document ingestion** — accepts UTF-8 `.txt` files and text-based `.pdf` files.
- **Local LLM extraction** — runs through Ollama without requiring an OpenAI API key or cloud inference billing.
- **Graph-based extraction** — coordinates reading, extraction, and validation with LangGraph.
- **Structured process output** — captures process name, ordered steps, roles, explicit prerequisites, and conditions for conditional steps.
- **Branch and exception preservation** — prompts the model to retain IF/WHEN/UNLESS rules, approval gates, missing-information returns, escalations, and alternate paths.
- **Schema and dependency checks** — validates required fields, unique step IDs, and references to existing dependency IDs; common `N/A` placeholders in dependency lists are normalized to `[]`.
- **Persistent records** — uses SQLAlchemy with SQLite for a lightweight local setup; PostgreSQL is available through the optional Docker Compose configuration.
- **Human review** — exposes endpoints to retrieve process records and mark them as pending, approved, or rejected.
- **Five-SOP coverage runner** — runs all bundled sample SOPs against the configured local Ollama model and checks required evidence, conditional capture, and dependency integrity.

> **Confidence note:** The confidence score is an LLM-generated indicator of clarity/completeness. It is not a calibrated probability or a verified accuracy score. Human review is required before using extracted processes operationally.

## Technology stack

| Area | Technologies |
|---|---|
| Frontend | Next.js 16, React 19, TypeScript |
| Backend | Python 3.11+, FastAPI, Uvicorn |
| Local LLM workflow | Ollama, LangChain Ollama integration, LangGraph |
| Data validation | Pydantic |
| Persistence | SQLAlchemy, SQLite, PostgreSQL (optional) |
| PDF parsing | PyMuPDF (text-based PDFs) |
| Testing | pytest |
| Local infrastructure | Ollama; Docker Compose optional |

## Project structure

```text
sop-workflow-platform/
├── backend/
│   ├── app/
│   │   ├── config.py
│   │   ├── database.py
│   │   ├── document_reader.py
│   │   ├── extraction_graph.py
│   │   ├── extraction_utils.py
│   │   ├── main.py
│   │   └── schemas.py
│   ├── data/
│   │   ├── evaluation_criteria.json
│   │   └── sample_sops/                 # Five example SOPs
│   ├── tests/
│   ├── evaluate.py
│   ├── evaluate_sample_sops.py          # Live local-model coverage runner
│   └── requirements.txt
├── frontend/
│   └── app/
├── assets/
│   ├── architecture.svg
│   └── hero-banner.jpg
├── OLLAMA_LOCAL_SETUP.md
└── README.md
```

## Getting started (local Ollama)

### Prerequisites

- Python 3.11 or newer
- Node.js 20 or newer and npm
- [Ollama](https://ollama.com/download) installed and running

No OpenAI API key is required for the default local setup.

### 1. Confirm an Ollama model is available

```bash
ollama list
```

The default configuration uses `granite3.3:2b`. To download it if needed:

```bash
ollama pull granite3.3:2b
```

The already-installed `qwen3:4b-instruct` model can also be used by changing `OLLAMA_MODEL` in `backend/.env`; it may use more memory.

### 2. Set up the backend

From the repository root:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r backend/requirements.txt
cp backend/.env.example backend/.env
```

The default environment uses local Ollama and SQLite:

```env
LLM_PROVIDER=ollama
OLLAMA_MODEL=granite3.3:2b
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_NUM_CTX=4096
DATABASE_URL=sqlite:///./sop_workflow.db
CORS_ORIGINS=http://localhost:3000
MAX_UPLOAD_MB=10
```

Start the API:

```bash
cd backend
source ../.venv/bin/activate
uvicorn app.main:app --reload --port 8001
```

API URLs:

- API: `http://localhost:8001`
- Swagger UI: `http://localhost:8001/docs`
- Health check: `http://localhost:8001/health`

Keep Ollama running while using the API.

### 3. Start the frontend

Open a second terminal at the repository root:

```bash
cd frontend
npm install
cp .env.example .env.local
npm run dev
```

Open `http://localhost:3000`.

### 4. Optional: PostgreSQL with Docker Compose

The default local setup uses SQLite and does not need Docker. The provided Compose configuration is intended for local development; review its environment and host-to-Ollama connectivity before using it.

## API reference

| Method | Endpoint | Purpose |
|---|---|---|
| `GET` | `/health` | Check API status |
| `POST` | `/extract_process` | Upload an SOP and extract its process model (`multipart/form-data`, field: `file`) |
| `GET` | `/processes` | List recent process records |
| `GET` | `/processes/{record_id}` | Retrieve one extracted process |
| `PATCH` | `/processes/{record_id}/review` | Update review status and optionally submit an edited process model |

Each step includes `step_id`, `action`, `role`, `dependencies`, and an optional `condition`. A null condition means the step is unconditional.

## Tests and five-SOP evaluation

Run unit tests from the repository root:

```bash
python -m pytest backend/tests -q
```

Run the five sample SOPs through your configured local Ollama model from `backend/`:

```bash
cd backend
source ../.venv/bin/activate
python evaluate_sample_sops.py
```

The runner checks key evidence from each source SOP, whether the conditional clause is represented in a step's `condition` field, and whether dependencies refer to known step IDs. A detailed JSON report is written to `/tmp/sop-workflow-evaluation-report.json`.

**Interpretation:** this is a lightweight regression and evidence-coverage check. It is not a human-verified semantic accuracy benchmark. Inspect each extracted process against its source SOP, especially branches, exceptions, and business decisions.

## Current scope and limitations

This is a development project. Before using real company SOPs operationally, add authentication and role-based authorization, rate limiting, upload malware scanning, database migrations, and broader integration tests. PDF parsing currently requires selectable text; scanned-image PDFs need OCR support.

---

<div align="center">

**Built to make process documentation easier to structure, inspect, and improve.**

</div>
