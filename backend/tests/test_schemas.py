import pytest
from pydantic import ValidationError
from app.schemas import ProcessModel

def test_process_model_accepts_valid_workflow():
    model = ProcessModel(process_name="Purchase Approval", confidence_score=0.8,
                         steps=[{"step_id":"S1","action":"Submit request","role":"Employee","dependencies":[]}])
    assert model.steps[0].step_id == "S1"

def test_confidence_must_be_between_zero_and_one():
    with pytest.raises(ValidationError):
        ProcessModel(process_name="Bad", confidence_score=1.2,
                     steps=[{"step_id":"S1","action":"Do work","role":"Staff","dependencies":[]}])
