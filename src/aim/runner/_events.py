from datetime import datetime
from typing import Annotated, Literal

from pydantic import Field

from aim.runner._environment import EnvironmentRef
from aim.runner._model import Model
from aim.runner._result import Attempt, AttemptStatus, Outcome, TaskRunId, Usage
from aim.runner._setups import AgentSetup


class _EventBase(Model):
    task_run_id: TaskRunId
    seq: int
    at: datetime


class TaskRunStarted(_EventBase):
    type: Literal["task_run_started"] = "task_run_started"


class AttemptStarted(_EventBase):
    type: Literal["attempt_started"] = "attempt_started"
    number: int
    agent_setup: AgentSetup


class AttemptSkipped(_EventBase):
    """An Agent setup that could not start, such as one out of Quota (ADR 0005)."""

    type: Literal["attempt_skipped"] = "attempt_skipped"
    number: int
    status: AttemptStatus


class AgentActivity(_EventBase):
    type: Literal["agent_activity"] = "agent_activity"
    kind: Literal["message", "tool_use", "tool_result"]
    text: str


class UsageUpdated(_EventBase):
    """The Attempt's usage so far."""

    type: Literal["usage_updated"] = "usage_updated"
    usage: Usage


class StartedOver(_EventBase):
    """The agent got a fresh Environment within its Attempt (ADR 0009)."""

    type: Literal["started_over"] = "started_over"
    number: int
    environment: EnvironmentRef


class AttemptEnded(_EventBase):
    type: Literal["attempt_ended"] = "attempt_ended"
    attempt: Attempt


class TaskRunEnded(_EventBase):
    """Only the outcome, so events are not generic. The typed result comes from result()."""

    type: Literal["task_run_ended"] = "task_run_ended"
    outcome: Outcome


type TaskRunEvent = Annotated[
    TaskRunStarted
    | AttemptStarted
    | AttemptSkipped
    | AgentActivity
    | UsageUpdated
    | StartedOver
    | AttemptEnded
    | TaskRunEnded,
    Field(discriminator="type"),
]


class Running(Model):
    """The Task run is working. attempt is None until the first Attempt starts."""

    state: Literal["running"] = "running"
    attempt: int | None


class Ended(Model):
    state: Literal["ended"] = "ended"
    outcome: Outcome


class Errored(Model):
    """An exception inside the runner, which is not an outcome (ADR 0014)."""

    state: Literal["errored"] = "errored"
    message: str


type TaskRunStatus = Annotated[Running | Ended | Errored, Field(discriminator="state")]
