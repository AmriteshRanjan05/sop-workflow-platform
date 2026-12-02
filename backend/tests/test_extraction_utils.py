import pytest

from app.extraction_utils import (
    normalize_extracted_process_payload,
    validate_extracted_process_payload,
)


def base_payload():
    return {
        "process_name": "Purchase Request",
        "steps": [
            {
                "step_id": "S1",
                "action": "Complete the purchase request",
                "role": "Employee",
                "dependencies": ["N/A"],
                "condition": "N/A",
            },
            {
                "step_id": "S2",
                "action": "Submit the request",
                "role": "Employee",
                "dependencies": [" S1 "],
                "condition": None,
            },
        ],
        "confidence_score": 0.75,
    }


def test_n_a_dependency_becomes_empty_list():
    result = normalize_extracted_process_payload(base_payload())
    assert result["steps"][0]["dependencies"] == []


def test_valid_dependency_is_trimmed_and_preserved():
    result = normalize_extracted_process_payload(base_payload())
    assert result["steps"][1]["dependencies"] == ["S1"]


def test_placeholder_condition_becomes_none():
    result = normalize_extracted_process_payload(base_payload())
    assert result["steps"][0]["condition"] is None


def test_real_conditional_instruction_is_preserved():
    payload = base_payload()
    payload["steps"][1]["condition"] = "If the request is approved"
    result = validate_extracted_process_payload(payload)
    assert result.steps[1].condition == "If the request is approved"


def test_unknown_dependency_is_rejected():
    payload = base_payload()
    payload["steps"][1]["dependencies"] = ["S99"]
    with pytest.raises(ValueError, match="unknown dependency IDs"):
        validate_extracted_process_payload(payload)


def test_duplicate_step_ids_are_rejected():
    payload = base_payload()
    payload["steps"][1]["step_id"] = "S1"
    with pytest.raises(ValueError, match="must be unique"):
        validate_extracted_process_payload(payload)
