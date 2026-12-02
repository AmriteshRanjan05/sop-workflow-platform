from evaluate import field_accuracy

def test_nested_step_fields_are_scored_individually():
    expected={"process_name":"Purchase","steps":[{"step_id":"S1","action":"Submit","role":"Employee","dependencies":[]}] }
    actual={"process_name":"Purchase","steps":[{"step_id":"S1","action":"Submit","role":"Manager","dependencies":[]}] }
    result=field_accuracy(expected,actual)
    assert result["correct_fields"] == 4
    assert result["expected_fields"] == 5
    assert result["field_accuracy_score"] == 0.8
