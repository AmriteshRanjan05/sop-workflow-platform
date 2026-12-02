"""Run the five bundled SOPs through the local Ollama pipeline and check evidence coverage.

This is a lightweight regression/coverage check, not a human-verified semantic accuracy score.
Run from the backend directory with the project's virtual environment active.
"""

import json
import sys
from pathlib import Path
from typing import Any

from app.extraction_graph import workflow_graph

BACKEND_DIR = Path(__file__).resolve().parent
SAMPLE_DIR = BACKEND_DIR / "data" / "sample_sops"
CRITERIA_FILE = BACKEND_DIR / "data" / "evaluation_criteria.json"
REPORT_FILE = Path("/tmp/sop-workflow-evaluation-report.json")


def collect_text(process: dict[str, Any]) -> str:
    parts = [str(process.get("process_name", ""))]
    for step in process.get("steps", []):
        parts.extend([
            str(step.get("action", "")),
            str(step.get("role", "")),
            str(step.get("condition") or ""),
        ])
    return " ".join(parts).casefold()


def phrase_match(text: str, phrases: list[str]) -> bool:
    return any(phrase.casefold() in text for phrase in phrases)


def evaluate_case(case: dict[str, Any]) -> dict[str, Any]:
    file_path = SAMPLE_DIR / case["filename"]
    result = workflow_graph.invoke({
        "filename": file_path.name,
        "raw_bytes": file_path.read_bytes(),
    })

    if result.get("error"):
        return {
            "case_id": case["case_id"],
            "filename": case["filename"],
            "status": "ERROR",
            "error": result["error"],
        }

    process = result["process"]
    text = collect_text(process)
    checks = []

    for item in case.get("must_cover", []):
        matched = phrase_match(text, item["phrases"])
        checks.append({
            "check": item["name"],
            "passed": matched,
        })

    conditions = [
        str(step.get("condition") or "").casefold()
        for step in process.get("steps", [])
    ]
    condition_phrases = case.get("must_capture_condition")
    if condition_phrases:
        condition_match = any(
            phrase_match(condition, condition_phrases)
            for condition in conditions
        )
        checks.append({
            "check": "conditional branch represented in condition field",
            "passed": condition_match,
        })

    step_ids = {step.get("step_id") for step in process.get("steps", [])}
    bad_dependencies = sorted({
        dependency
        for step in process.get("steps", [])
        for dependency in step.get("dependencies", [])
        if dependency not in step_ids
    })
    checks.append({
        "check": "all dependency IDs refer to extracted steps",
        "passed": not bad_dependencies,
    })

    passed = sum(1 for check in checks if check["passed"])
    total = len(checks)
    return {
        "case_id": case["case_id"],
        "filename": case["filename"],
        "status": "PASS" if passed == total else "REVIEW",
        "coverage_score": round(passed / total, 4) if total else 1.0,
        "checks_passed": passed,
        "checks_total": total,
        "step_count": len(process.get("steps", [])),
        "process": process,
        "bad_dependencies": bad_dependencies,
        "checks": checks,
    }


def main() -> int:
    if not CRITERIA_FILE.exists():
        print(f"Missing evaluation criteria: {CRITERIA_FILE}", file=sys.stderr)
        return 2

    cases = json.loads(CRITERIA_FILE.read_text(encoding="utf-8"))
    reports = []
    print("Running local Ollama extraction against the five bundled SOPs...\n")

    for case in cases:
        print(f"[{case['case_id']}] {case['filename']} ...", flush=True)
        try:
            report = evaluate_case(case)
        except Exception as exc:
            report = {
                "case_id": case["case_id"],
                "filename": case["filename"],
                "status": "ERROR",
                "error": f"{type(exc).__name__}: {exc}",
            }
        reports.append(report)

        if report["status"] == "ERROR":
            print(f"  ERROR: {report['error']}")
        else:
            print(
                f"  {report['status']} — {report['checks_passed']}/"
                f"{report['checks_total']} evidence/dependency checks; "
                f"{report['step_count']} steps; "
                f"coverage {report['coverage_score']:.0%}"
            )
            for check in report["checks"]:
                if not check["passed"]:
                    print(f"    REVIEW: {check['check']}")

    successful = [item for item in reports if item["status"] != "ERROR"]
    total_checks = sum(item["checks_total"] for item in successful)
    passed_checks = sum(item["checks_passed"] for item in successful)
    overall = passed_checks / total_checks if total_checks else 0.0

    payload = {
        "model": "configured Ollama model",
        "overall_status": "PASS" if len(successful) == len(cases) and all(x["status"] == "PASS" for x in successful) else "REVIEW",
        "overall_coverage_score": round(overall, 4),
        "cases_total": len(cases),
        "cases_completed": len(successful),
        "checks_passed": passed_checks,
        "checks_total": total_checks,
        "results": reports,
        "note": "Evidence coverage is a lightweight regression signal, not a human-verified semantic accuracy score.",
    }
    REPORT_FILE.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")

    print("\nSummary")
    print(f"  Cases completed: {len(successful)}/{len(cases)}")
    print(f"  Evidence checks: {passed_checks}/{total_checks} ({overall:.0%})")
    print(f"  Overall status: {payload['overall_status']}")
    print(f"  Full JSON report: {REPORT_FILE}")
    return 0 if payload["overall_status"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
