"""Evaluate extracted process JSON against a small ground-truth dataset.

Field Accuracy Score = correctly matched scalar/list fields / total expected fields.
This is a simple transparent baseline, not a substitute for domain-expert review.
"""
import json
from pathlib import Path
from typing import Any

DATA = Path(__file__).parent / "data" / "evaluation_cases.json"

def flatten(value: Any, prefix: str = "") -> dict[str, Any]:
    out = {}
    if isinstance(value, dict):
        for key, child in value.items():
            out.update(flatten(child, f"{prefix}.{key}" if prefix else key))
    elif isinstance(value, list):
        if not value:
            out[prefix] = []
        else:
            for index, child in enumerate(value):
                out.update(flatten(child, f"{prefix}[{index}]"))
    else:
        out[prefix] = value
    return out

def field_accuracy(expected: dict, actual: dict) -> dict:
    e, a = flatten(expected), flatten(actual)
    keys = list(e)
    unexpected = [key for key in a if key not in e]
    matches = sum(1 for key in keys if key in a and a[key] == e[key])
    denominator = len(keys) + len(unexpected)
    return {"correct_fields": matches, "expected_fields": len(keys),
            "unexpected_fields": unexpected,
            "field_accuracy_score": round(matches / denominator, 4) if denominator else 1.0,
            "missing_fields": [key for key in keys if key not in a],
            "mismatched_fields": [key for key in keys if key in a and a[key] != e[key]]}

def main():
    cases = json.loads(DATA.read_text(encoding="utf-8"))
    total_correct = total_expected = 0
    for case in cases:
        # Replace this fixture with model output captured from /extract_process.
        result = field_accuracy(case["expected"], case.get("predicted", {}))
        total_correct += result["correct_fields"]
        total_expected += result["expected_fields"]
        print(case["case_id"], result)
    print({"overall_field_accuracy_score": round(total_correct/total_expected, 4) if total_expected else 0.0,
           "correct_fields": total_correct, "expected_fields": total_expected})

if __name__ == "__main__":
    main()
