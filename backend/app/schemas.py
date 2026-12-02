from pydantic import BaseModel, Field, ConfigDict

class ProcessStep(BaseModel):
    step_id: str = Field(min_length=1)
    action: str = Field(min_length=1)
    role: str = Field(min_length=1)
    dependencies: list[str] = Field(default_factory=list)

class ProcessModel(BaseModel):
    process_name: str = Field(min_length=1)
    steps: list[ProcessStep] = Field(min_length=1)
    confidence_score: float = Field(ge=0.0, le=1.0)

class ExtractionResponse(BaseModel):
    id: str
    source_filename: str
    process: ProcessModel
    review_status: str

class ReviewUpdate(BaseModel):
    review_status: str = Field(pattern="^(approved|rejected|pending)$")
    process: ProcessModel | None = None

class ProcessListItem(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str
    source_filename: str
    process_name: str
    confidence_score: float
    review_status: str
