"""Normalization and validation helpers for structured LLM process output."""

from copy import deepcopy
from typing import Any

from .schemas import ProcessModel

_PLACEHOLDERS = {"", "n/a", "na", "none", "null", "not applicable", "not specified"}


def _is_placeholder(value: Any) -> bool:
    return isinstance(value, str) and value.strip().lower() in _PLACEHOLDERS


def normalize_extracted_process_payload(payload: dict[str, Any]) -> dict[str, Any]:
    """Normalize common LLM placeholders without inventing process content.

    In particular, Ollama models sometimes return ["N/A"] for a step with no
    prerequisites. The API contract represents that as an empty list instead.
    """
    if not isinstance(payload, dict):
        raise ValueError("The extracted process must be a JSON object.")

    normalized = deepcopy(payload)
    steps = normalized.get("steps", [])
    if not isinstance(steps, list):
        return normalized

    for step in steps:
        if not isinstance(step, dict):
            continue

        dependencies = step.get("dependencies", [])
        if dependencies is None or _is_placeholder(dependencies):
            step["dependencies"] = []
        elif isinstance(dependencies, str):
            # Be tolerant of a model returning a single dependency as a string.
            step["dependencies"] = [part.strip() for part in dependencies.split(",") if part.strip()]
        elif isinstance(dependencies, list):
            cleaned: list[str] = []
            for dependency in dependencies:
                if dependency is None or _is_placeholder(dependency):
                    continue
                if not isinstance(dependency, str):
                    raise ValueError("Each dependency must be a step ID string.")
                dependency = dependency.strip()
                if dependency:
                    cleaned.append(dependency)
            step["dependencies"] = cleaned

        condition = step.get("condition")
        if condition is None or _is_placeholder(condition):
            step["condition"] = None
        elif isinstance(condition, str):
            step["condition"] = condition.strip() or None

    return normalized


def validate_extracted_process_payload(payload: dict[str, Any]) -> ProcessModel:
    """Normalize, apply the Pydantic schema, and validate dependency references."""
    normalized = normalize_extracted_process_payload(payload)
    process = ProcessModel.model_validate(normalized)

    step_ids = [step.step_id for step in process.steps]
    if len(set(step_ids)) != len(step_ids):
        raise ValueError("Validation failed: step_id values must be unique.")

    known_ids = set(step_ids)
    unknown = {
        dependency
        for step in process.steps
        for dependency in step.dependencies
        if dependency not in known_ids
    }
    if unknown:
        raise ValueError(f"Validation failed: unknown dependency IDs: {sorted(unknown)}")

    return process
