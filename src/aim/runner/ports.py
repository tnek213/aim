"""The runner's driven ports (ADR 0011). Adapters implement these, and the runner never imports
an adapter."""

from collections.abc import AsyncIterator
from datetime import datetime, timedelta
from decimal import Decimal
from pathlib import PurePosixPath
from typing import Annotated, Literal, Protocol

from pydantic import Field, JsonValue

from aim.runner._environment import EnvironmentRef
from aim.runner._model import Model
from aim.runner._request import Brief
from aim.runner._result import Attempt, Outcome, TaskRunId, Usage
from aim.runner._setups import AgentSetup, AvailableAgentSetup, Estimate, QuotaWindow, ResumeHandle

# The lines a harness adapter turns its harness's output into. A fake harness reads them as JSON
# lines from its fixture scripts (ADR 0018).


class Activity(Model):
    type: Literal["activity"] = "activity"
    kind: Literal["message", "tool_use", "tool_result"]
    text: str
    raw: JsonValue = None


class UsageReported(Model):
    """Usage so far in the session, as the harness reports it."""

    type: Literal["usage"] = "usage"
    input_tokens: int
    output_tokens: int
    cost: Decimal | None = None


class QuotaObserved(Model):
    type: Literal["quota_observed"] = "quota_observed"
    windows: list[QuotaWindow]


type HarnessEvent = Annotated[Activity | UsageReported | QuotaObserved, Field(discriminator="type")]


class Finished(Model):
    """The agent ended and reported back with an envelope, not yet checked by the runner."""

    type: Literal["finished"] = "finished"
    envelope: JsonValue
    final_message: str | None = None


class CouldNotStart(Model):
    type: Literal["could_not_start"] = "could_not_start"
    reason: str


class Crashed(Model):
    type: Literal["crashed"] = "crashed"
    exit_code: int
    stderr_tail: str = ""


type HarnessExit = Annotated[Finished | CouldNotStart | Crashed, Field(discriminator="type")]

type HarnessLine = Annotated[
    Activity | UsageReported | QuotaObserved | Finished | CouldNotStart | Crashed,
    Field(discriminator="type"),
]


class AgentSession(Protocol):
    """One agent at work. Read every event, then wait for how it ended."""

    def events(self) -> AsyncIterator[HarnessEvent]: ...

    async def wait(self) -> HarnessExit: ...

    async def close(self) -> None:
        """Stops the agent if it still runs. Safe to call more than once."""
        ...


class Harness(Protocol):
    async def list_agent_setups(self) -> list[AvailableAgentSetup]:
        """The Agent setups available right now, with their Quota, read fresh on every call."""
        ...

    async def corrected_estimate(self, setup: AgentSetup, estimate: Estimate) -> Estimate:
        """The estimate corrected by what earlier Attempts with this setup used (ADR 0006)."""
        ...

    async def learn_from_attempt(self, setup: AgentSetup, estimate: Estimate, usage: Usage) -> None:
        """Compares what an Attempt used with its estimate, for later corrections."""
        ...

    def start(
        self,
        setup: AgentSetup,
        environment: EnvironmentRef,
        instructions: str,
        envelope_schema: dict[str, JsonValue],
        session_id: str,
    ) -> AgentSession: ...

    def resume(
        self, handle: ResumeHandle, environment: EnvironmentRef, message: str
    ) -> AgentSession:
        """Goes on in an earlier session (ADR 0015)."""
        ...


class Environments(Protocol):
    async def changed_files(self, environment: EnvironmentRef) -> list[PurePosixPath]:
        """The files changed since the environment was made, relative to it."""
        ...

    async def fresh(self, environment: EnvironmentRef) -> EnvironmentRef:
        """A new environment from the same starting point, for an agent that starts over."""
        ...

    async def remove(self, environment: EnvironmentRef) -> None: ...


class TaskRunRecord(Model):
    task_run_id: TaskRunId
    brief: Brief
    attempts: list[Attempt]
    outcome: Outcome | None
    # Set when the runner errored, which is not an outcome (ADR 0014).
    error: str | None = None


class RecordStore(Protocol):
    """Written as the Task run goes, so an interrupted one is found after a restart."""

    async def create_task_run(self, task_run_id: TaskRunId, brief: Brief) -> None: ...

    async def write_attempt(self, task_run_id: TaskRunId, attempt: Attempt) -> None:
        """Adds the Attempt, or replaces the one with the same number."""
        ...

    async def append_transcript(self, transcript_id: str, line: JsonValue) -> None: ...

    async def finish_task_run(self, task_run_id: TaskRunId, outcome: Outcome) -> None: ...

    async def record_error(self, task_run_id: TaskRunId, message: str) -> None:
        """The Task run errored, which is not an outcome (ADR 0014)."""
        ...

    async def get_task_run(self, task_run_id: TaskRunId) -> TaskRunRecord | None: ...


class Clock(Protocol):
    def now(self) -> datetime: ...

    async def sleep(self, delay: timedelta) -> None: ...
