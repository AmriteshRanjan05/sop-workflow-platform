# Local run and screenshot checklist (macOS)

Use this after applying the README and `assets/` folder to `~/Projects/sop-workflow-platform`.

## 1. Backend setup

Open Terminal:

```bash
cd ~/Projects/sop-workflow-platform/backend
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
cp .env.example .env
open -e .env
```

In `backend/.env`, use your own OpenAI API key. Do not paste it into chat or commit the `.env` file. For local SQLite, use:

```env
OPENAI_API_KEY=your_key_here
OPENAI_MODEL=gpt-4o-mini
DATABASE_URL=sqlite:///./sop_workflow.db
CORS_ORIGINS=http://localhost:3000
MAX_UPLOAD_MB=10
```

Run backend tests:

```bash
python -m pytest -q
```

Start the backend:

```bash
uvicorn app.main:app --reload --port 8001
```

Check `http://localhost:8001/health` and `http://localhost:8001/docs`.

## 2. Frontend setup

Open a second Terminal window:

```bash
cd ~/Projects/sop-workflow-platform/frontend
cp .env.example .env.local
npm install
npm run dev
```

Open `http://localhost:3000`.

## 3. Capture genuine screenshots

Take these screenshots from the running browser:

1. **Upload screen:** the initial SOP Workflow Reviewer page at `http://localhost:3000`.
2. **Extracted workflow:** upload `backend/data/sample_sops/01_purchase_request.txt` and capture the returned process, step cards, confidence indicator, and review controls.
3. **API docs (optional):** capture `http://localhost:8001/docs` showing the available endpoints.

On macOS, use `Shift + Command + 4` to select an area or `Shift + Command + 5` for screenshot controls. Save screenshots under:

```text
~/Projects/sop-workflow-platform/assets/screenshots/
```

Suggested filenames:

- `upload-screen.png`
- `extracted-workflow.png`
- `api-docs.png`

Do not include API keys, personal data, or real company SOPs in screenshots. Use the supplied sample SOP.

## 4. Commit the visuals and README

After extracting the visual enhancement ZIP into the project root:

```bash
cd ~/Projects/sop-workflow-platform
git add README.md assets
git commit -m "docs: add project visuals and architecture diagram"
git push
```

After genuine screenshots are saved, add them and update the README screenshot section before committing them.

## Notes

- The live extraction endpoint requires a valid OpenAI API key and available API quota.
- Keep `backend/.env`, `frontend/.env.local`, `.venv/`, `node_modules/`, and generated database files untracked; the existing `.gitignore` excludes them.
- The current PDF reader expects selectable/extractable text; scanned-image PDFs need OCR support, which is not currently implemented.
