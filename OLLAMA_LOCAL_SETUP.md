# Local Ollama setup (macOS)

This version uses the Ollama server on your Mac. It does not require an OpenAI API key or OpenAI API billing.

## Model choice for an 8 GB Apple Silicon Mac

The default is `granite3.3:2b`, which is the smaller model already installed on this machine. It is the lower-memory starting point. If its extraction quality is not sufficient, test the already-installed `qwen3:4b-instruct` model by changing `OLLAMA_MODEL` in `backend/.env` to that exact name. Qwen 3 4B may use more unified memory, so close memory-heavy apps while testing.

## 1. Check that Ollama is running

In a new Terminal window:

```bash
ollama list
curl http://localhost:11434/api/tags
```

The first command should show the installed models. The second should return JSON listing the local models. If it says the connection was refused, open the Ollama app. Alternatively, run `ollama serve` in its own Terminal window and leave it running.

## 2. Install/update the project dependencies

The existing virtual environment was created in the repository root (`~/Projects/sop-workflow-platform/.venv`). Reuse it:

```bash
cd ~/Projects/sop-workflow-platform
source .venv/bin/activate
python -m pip install -r backend/requirements.txt
```

If a dependency resolver reports a version conflict, stop and save the complete error output before trying to change versions manually.

## 3. Configure local settings

```bash
cd ~/Projects/sop-workflow-platform
cp backend/.env.example backend/.env
open -e backend/.env
```

The defaults need no API key. The key settings are:

```env
LLM_PROVIDER=ollama
OLLAMA_MODEL=granite3.3:2b
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_NUM_CTX=4096
DATABASE_URL=sqlite:///./sop_workflow.db
CORS_ORIGINS=http://localhost:3000
MAX_UPLOAD_MB=10
```

Save the file. Do not commit `backend/.env`.

## 4. Run backend tests

```bash
cd ~/Projects/sop-workflow-platform
source .venv/bin/activate
python -m pytest backend/tests -q
```

## 5. Start the API

In the first Terminal window:

```bash
cd ~/Projects/sop-workflow-platform/backend
source ../.venv/bin/activate
uvicorn app.main:app --reload --port 8001
```

Check these URLs in a browser:

- `http://localhost:8001/health`
- `http://localhost:8001/docs`

Keep this Terminal window open while using the app.

## 6. Start the frontend

Open a second Terminal window:

```bash
cd ~/Projects/sop-workflow-platform/frontend
npm install
cp .env.example .env.local
npm run dev
```

Open `http://localhost:3000`.

## 7. Test a sample SOP and capture screenshots

Use `backend/data/sample_sops/01_purchase_request.txt` in the upload UI. Capture the upload view and the extracted workflow after the API returns successfully. Save screenshots to `assets/screenshots/` and ensure they contain no secrets or personal data.

## Troubleshooting

- **Connection refused to port 11434:** open the Ollama app or start `ollama serve` in its own Terminal.
- **Model not found:** run `ollama pull granite3.3:2b`, or set `OLLAMA_MODEL` to an exact name from `ollama list`.
- **Slow inference or memory pressure:** start with `granite3.3:2b`, set `OLLAMA_NUM_CTX=2048`, and close unused apps. Try Qwen 3 4B only if you need better extraction quality.
- **Local API is reachable but model response fails:** check `ollama ps`, test `ollama run granite3.3:2b`, and inspect the backend error message.
- **Do not expose port 11434 to the public internet.** The default Ollama listener is intended for local use.

## Docker note

The optional Compose API service uses `host.docker.internal:11434` to reach Ollama running on the Mac host. The local, non-Docker setup above is simpler and recommended for this laptop.
