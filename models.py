from typing import List, Literal
from pydantic import BaseModel, Field


class RubricCheck(BaseModel):
    criterion: str
    weight: int
    status: Literal["PASS", "FAIL"]
    reason: str


class EvaluationResult(BaseModel):
    checks: List[RubricCheck]

    overall_status: Literal["PASS", "FAIL"]

    failed_reasons: List[str] = Field(
        default_factory=list
    )

    improvement_instructions: List[str] = Field(
        default_factory=list
    )


class RejectionEntry(BaseModel):
    attempt: int
    lesson: str
    failed_reasons: List[str]
    improvement_instructions: List[str]


class WorkflowState(BaseModel):
    topic: str

    lesson: str = ""

    attempt: int = 1

    force_bad_first_attempt: bool = False

    evaluation: EvaluationResult | None = None

    rejection_log: List[RejectionEntry] = Field(
        default_factory=list
    )

    memory_feedback: List[str] = Field(
        default_factory=list
    )

    final_status: Literal[
        "RUNNING",
        "PASSED",
        "MAX_RETRIES_REACHED"
    ] = "RUNNING"