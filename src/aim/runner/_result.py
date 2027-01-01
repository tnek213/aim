from datetime import timedelta
from decimal import Decimal
from enum import StrEnum
from pathlib import PurePosixPath
from typing import Annotated, Literal, Self
from uuid import UUID

from pydantic import BaseModel, Field, field_validator, model_validator

from aim.runner._environment import EnvironmentRef
from aim.runner._model import Model
from aim.runner._setups import AgentSetup, Estimate, Limits, ResumeHandle

type TaskRunId = UUID


class Outcome(StrEnum):
    """Why a Task run stopped. None dooms the Task (ADR 0013)."""

    DONE = "done"
    AWAITING_VERIFICATION = "awaiting_verification"
    NEEDS_INPUT = "needs_input"
    GAVE_UP = "gave_up"
    LIMIT_REACHED = "limit_reached"
    FAILED = "failed"
    UNAVAILABLE = "unavailable"
    CANCELLED = "cancelled"
    # Only in the Record store: AIM died, so nobody was left to get a result (ADR 0010).
    INTERRUPTED = "interrupted"


class AttemptStatus(StrEnum):
    # Only in the Record store, while the agent works.
    RUNNING = "running"
    DONE = "done"
    UNAVAILABLE = "unavailable"
    NOT_ENOUGH_QUOTA = "not_enough_quota"
    FAILED = "failed"
    LIMIT_REACHED = "limit_reached"
    GAVE_UP = "gave_up"
    NEEDS_INPUT = "needs_input"
    CANCELLED = "cancelled"
    INTERRUPTED = "interrupted"


class Usage(Model):
    duration: timedelta = timedelta(0)
    input_tokens: int = 0
    output_tokens: int = 0
    cost: Decimal | None = None
    quota_share: float | None = None


class EvidenceKind(StrEnum):
    COMMAND = "command"
    TEST = "test"
    INSPECTION = "inspection"
    # Only for a criterion the Ticket marks for a human (ADR 0016).
    HUMAN = "human"


class Evidence(Model):
    """How one acceptance criterion was checked, pointing to it by its number from 1."""

    criterion: Annotated[int, Field(ge=1)]
    kind: EvidenceKind
    command: str | None = None
    how_checked: str

    @field_validator("how_checked")
    @classmethod
    def _how_checked_not_empty(cls, how_checked: str) -> str:
        if not how_checked.strip():
            raise ValueError("evidence must say how the criterion was checked")
        return how_checked


class Assumption(Model):
    """A question the agent answered itself to keep going (ADR 0013)."""

    question: str
    assumed: str
    why: str


class Handover(Model):
    did: str
    approach_still_right: bool
    problems: str
    next_step: str
    # Added by the runner, which knows them for certain (ADR 0009).
    changed_files: list[PurePosixPath] = Field(default_factory=list)


class Attempt(Model):
    number: int
    agent_setup: AgentSetup
    status: AttemptStatus
    reason: str | None = None
    final_message: str | None = None
    usage: Usage = Usage()
    estimate: Estimate = Estimate()
    limits: Limits = Limits()
    start_overs: int = 0
    environment: EnvironmentRef
    changed_files: list[PurePosixPath] = Field(default_factory=list)
    resume_handle: ResumeHandle | None = None
    transcript_id: str


class _ResultBase(Model):
    task_run_id: TaskRunId
    attempts: list[Attempt]
    resume_handle: ResumeHandle | None = None
    environment: EnvironmentRef

    @model_validator(mode="after")
    def _attempts_have_ended(self) -> Self:
        if any(a.status is AttemptStatus.RUNNING for a in self.attempts):
            raise ValueError("a result's attempts have always ended")
        return self


class Done[T: BaseModel](_ResultBase):
    outcome: Literal[Outcome.DONE] = Outcome.DONE
    answer: T
    evidence: list[Evidence]
    assumptions: list[Assumption] = Field(default_factory=list)


class AwaitingVerification[T: BaseModel](_ResultBase):
    outcome: Literal[Outcome.AWAITING_VERIFICATION] = Outcome.AWAITING_VERIFICATION
    answer: T
    evidence: list[Evidence]
    assumptions: list[Assumption] = Field(default_factory=list)


class NeedsInput(_ResultBase):
    outcome: Literal[Outcome.NEEDS_INPUT] = Outcome.NEEDS_INPUT
    question: str
    handover: Handover | None = None


class GaveUp(_ResultBase):
    outcome: Literal[Outcome.GAVE_UP] = Outcome.GAVE_UP
    handover: Handover | None = None


class LimitReached(_ResultBase):
    outcome: Literal[Outcome.LIMIT_REACHED] = Outcome.LIMIT_REACHED
    handover: Handover | None = None


class Failed(_ResultBase):
    outcome: Literal[Outcome.FAILED] = Outcome.FAILED
    handover: Handover | None = None


class Unavailable(_ResultBase):
    outcome: Literal[Outcome.UNAVAILABLE] = Outcome.UNAVAILABLE


class Cancelled(_ResultBase):
    outcome: Literal[Outcome.CANCELLED] = Outcome.CANCELLED
    handover: Handover | None = None


type TaskRunResult[T: BaseModel] = Annotated[
    Done[T]
    | AwaitingVerification[T]
    | NeedsInput
    | GaveUp
    | LimitReached
    | Failed
    | Unavailable
    | Cancelled,
    Field(discriminator="outcome"),
]
