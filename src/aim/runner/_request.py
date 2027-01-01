from datetime import timedelta
from enum import StrEnum
from typing import Annotated, Literal

from pydantic import BaseModel, Field, field_validator

from aim.runner._environment import EnvironmentRef
from aim.runner._model import Model
from aim.runner._result import Handover
from aim.runner._setups import AgentSetup, Estimate, Limits, ResumeHandle


class VerifiedBy(StrEnum):
    AGENT = "agent"
    HUMAN = "human"


class Criterion(Model):
    """One acceptance criterion, verbatim from the Ticket, marked by it for an agent or a
    human (ADR 0016)."""

    text: str
    verified_by: VerifiedBy = VerifiedBy.AGENT


class Brief(Model):
    """A Ticket's goal and acceptance criteria as written. It checks its own rules."""

    goal: str
    acceptance_criteria: Annotated[list[Criterion], Field(min_length=1)]

    @field_validator("goal")
    @classmethod
    def _goal_not_empty(cls, goal: str) -> str:
        if not goal.strip():
            raise ValueError("the goal is empty")
        return goal


class PlannedSetup(Model):
    agent_setup: AgentSetup
    # TODO(skeleton): the estimate only passes through, and reaching the limits is a path not built.
    estimate: Estimate = Estimate()
    limits: Limits = Limits()


class Answer(Model):
    type: Literal["answer"] = "answer"
    text: str


class Verdict(Model):
    """A human's judgement of a criterion marked for a human, by its number from 1."""

    type: Literal["verdict"] = "verdict"
    criterion: int
    accepted: bool
    feedback: str


class Correction(Model):
    """A human's correction of an Assumption, by its number from 1."""

    type: Literal["correction"] = "correction"
    assumption: int
    correction: str


type HumanReply = Annotated[Answer | Verdict | Correction, Field(discriminator="type")]


class Continuation(Model):
    """What a follow-up Task run goes on from (ADR 0015)."""

    handover: Handover | None = None
    human_replies: list[HumanReply] = Field(default_factory=list)
    resume_handle: ResumeHandle | None = None


class Summary(Model):
    """The answer model the front ends use until callers bring their own."""

    summary: str


class TaskRunRequest[T: BaseModel](Model):
    brief: Brief
    output_schema: type[T]
    environment: EnvironmentRef
    agent_setups: list[PlannedSetup]
    # TODO(skeleton): the runner ignores the allowed wait, and refuses a continuation.
    allowed_wait: timedelta = timedelta(0)
    continuation: Continuation | None = None
