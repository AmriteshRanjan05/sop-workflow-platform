# SOP extraction quality upgrade

This patch keeps the local Ollama + LangGraph architecture and improves process fidelity.

## What's changed

- Adds an optional `condition` field to each process step so IF/WHEN/UNLESS/ONLY AFTER clauses can be represented explicitly.
- Strengthens the extraction prompt to preserve exception paths, returns, rework, approvals/rejections, escalations, and decision conditions without inventing missing steps.
- Normalizes common model placeholders such as `N/A` and `None` in `dependencies` to `[]`; valid dependency IDs are retained and unknown IDs still fail validation.
- Adds six unit tests for placeholder normalization, conditional-field preservation, dependency integrity, and duplicate step IDs.
- Adds `evaluate_sample_sops.py`, a local Ollama runner for all five supplied SOPs. It checks evidence coverage, conditional-branch capture, and dependency integrity. This is a regression/coverage signal, not a human-verified semantic accuracy benchmark.
- Updates the frontend to display each condition and labels confidence as model-generated, not measured accuracy.

## Apply from the repository root

```bash
unzip -o ~/Downloads/SOP_Workflow_Quality_Upgrade.zip -d ~/Projects/sop-workflow-platform
```

Then in a terminal:

```bash
cd ~/Projects/sop-workflow-platform/backend
source ../.venv/bin/activate
python -m pytest tests -q
```

Expected: the existing three tests plus six new tests pass.

## Restart/reload

- The FastAPI server uses `--reload`, so backend changes should reload automatically.
- Next.js dev mode should pick up the changed page automatically. If it does not, stop only the frontend dev server with Ctrl+C in its terminal, then start it again using `npm run dev` from `frontend/`.

## Run all five sample SOPs

With Ollama running, execute from `backend/`:

```bash
python evaluate_sample_sops.py
```

This makes five local Ollama calls and writes a detailed JSON report to `/tmp/sop-workflow-evaluation-report.json`. Any missing required evidence or missing conditional branch is marked REVIEW. Review the actual extracted JSON before approving or using it.

## Do not commit immediately

First run the five-case evaluation, inspect the results, and take genuine screenshots of the UI. Keep all `.env` files and private documents out of Git.
