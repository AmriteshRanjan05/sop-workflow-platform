from pydantic import BaseModel, ConfigDict, Field


class ProcessStep(BaseModel):
    step_id: str = Field(
        min_length=1,
        description="A stable identifier such as S1, S2, in source order.",
    )
    action: str = Field(
        min_length=1,
        description="One explicit action performed by a person or system.",
    )
    role: str = Field(
        min_length=1,
        description="The responsible role stated in the SOP; use Unspecified if absent.",
    )
    dependencies: list[str] = Field(
        default_factory=list,
        description=(
            "IDs of steps that must happen before this step. Use [] when there are "
            "no explicit prerequisites; never use N/A, None, or placeholder strings."
        ),
    )
    condition: str | None = Field(
        default=None,
        description=(
            "The explicit condition under which this step or branch occurs. "
            "Use null for an unconditional step. Preserve conditions such as if, "
            "when, unless, only after, and approved claims."
        ),
    )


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
