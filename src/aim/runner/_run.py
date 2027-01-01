"""The runner's logic. The walking skeleton builds only the happy path: one Agent setup, one
Attempt, done. Every other path raises PathNotBuilt, naming what it will return."""

import asyncio
from collections.abc import AsyncIterator
from typing import cast
from uuid import uuid4

from pydantic import BaseModel, ValidationError

from aim.runner._envelope import Envelope, envelope_schema, instructions
from aim.runner._errors import InvalidTaskRunRequest, PathNotBuilt
from aim.runner._events import (
    AgentActivity,
    AttemptEnded,
    AttemptStarted,
    Ended,
    Errored,
    Running,
    TaskRunEnded,
    TaskRunEvent,
    TaskRunStarted,
    TaskRunStatus,
    UsageUpdated,
)
from aim.runner._request import Brief, TaskRunRequest, VerifiedBy
from aim.runner._result import (
    Attempt,
    AttemptStatus,
    Done,
    Evidence,
    EvidenceKind,
    Outcome,
    TaskRunId,
    TaskRunResult,
    Usage,
)
from aim.runner._setups import AgentSetup, AvailableAgentSetup, Estimate, Limits, ResumeHandle
from aim.runner.ports import (
    Activity,
    Clock,
    CouldNotStart,
    Crashed,
    Environments,
    Finished,
    Harness,
    QuotaObserved,
    RecordStore,
    UsageReported,
)


class _Feed[T: BaseModel]:
    """What the runner writes as a Task run goes and its handle reads."""

    def __init__(self) -> None:
        self.events: list[TaskRunEvent] = []
        self.status: TaskRunStatus = Running(attempt=None)
        self.result: TaskRunResult[T] | None = None
        self.error: Exception | None = None
        self.finished: asyncio.Event = asyncio.Event()
        self.changed: asyncio.Condition = asyncio.Condition()

    async def emit(self, event: TaskRunEvent) -> None:
        async with self.changed:
            self.events.append(event)
            self.changed.notify_all()

    async def end(self, result: TaskRunResult[T]) -> None:
        async with self.changed:
            self.result = result
            self.status = Ended(outcome=result.outcome)
            self.finished.set()
            self.changed.notify_all()

    async def fail(self, error: Exception) -> None:
        async with self.changed:
            self.error = error
            self.status = Errored(message=str(error))
            self.finished.set()
            self.changed.notify_all()


class TaskRun[T: BaseModel]:
    """The handle to one Task run, returned by AgentRunner.start() at once (ADR 0014)."""

    def __init__(self, task_run_id: TaskRunId, feed: _Feed[T]) -> None:
        self._id: TaskRunId = task_run_id
        self._feed: _Feed[T] = feed

    @property
    def id(self) -> TaskRunId:
        return self._id

    @property
    def status(self) -> TaskRunStatus:
        return self._feed.status

    async def events(self, after: int = -1) -> AsyncIterator[TaskRunEvent]:
        """Every event from the first, or those after seq `after`, then the new ones as they
        come. Ends after the last one, and raises the runner's error if it errored."""
        feed = self._feed
        next_index = after + 1
        while True:
            async with feed.changed:
                while len(feed.events) <= next_index and not feed.finished.is_set():
                    _ = await feed.changed.wait()
            while next_index < len(feed.events):
                yield feed.events[next_index]
                next_index += 1
            if feed.finished.is_set() and next_index >= len(feed.events):
                if feed.error is not None:
                    raise feed.error
                return

    async def cancel(self) -> None:
        # TODO(skeleton): stop the agent, ask for a Handover and end as cancelled (ADR 0010).
        raise PathNotBuilt(Outcome.CANCELLED, "ADR 0010", "cancelling a Task run")

    async def result(self) -> TaskRunResult[T]:
        """The typed result once the Task run ends. Raises the runner's error if it errored."""
        _ = await self._feed.finished.wait()
        if self._feed.error is not None:
            raise self._feed.error
        assert self._feed.result is not None
        return self._feed.result


class AgentRunner:
    """Gets a Task run done (ADR 0002). Each front end builds one with its adapters."""

    def __init__(
        self, *, harness: Harness, environments: Environments, records: RecordStore, clock: Clock
    ) -> None:
        self._harness: Harness = harness
        self._environments: Environments = environments
        self._records: RecordStore = records
        self._clock: Clock = clock
        self._running: set[asyncio.Task[None]] = set()

    async def list_agent_setups(self) -> list[AvailableAgentSetup]:
        return await self._harness.list_agent_setups()

    async def corrected_estimate(self, setup: AgentSetup, estimate: Estimate) -> Estimate:
        """For the Planner, which never reaches the Harness port itself (ADR 0014)."""
        return await self._harness.corrected_estimate(setup, estimate)

    def start[T: BaseModel](self, request: TaskRunRequest[T]) -> TaskRun[T]:
        """Checks the request and starts the Task run. Call it with an event loop running."""
        if not request.agent_setups:
            raise InvalidTaskRunRequest("a task run needs at least one agent setup")
        task_run_id = uuid4()
        feed: _Feed[T] = _Feed()
        task = asyncio.create_task(self._drive(task_run_id, request, feed))
        self._running.add(task)
        task.add_done_callback(self._running.discard)
        return TaskRun(task_run_id, feed)

    async def _drive[T: BaseModel](
        self, task_run_id: TaskRunId, request: TaskRunRequest[T], feed: _Feed[T]
    ) -> None:
        try:
            drive = _Drive(
                self._harness,
                self._environments,
                self._records,
                self._clock,
                task_run_id,
                request,
                feed,
            )
            result = await drive.run()
        except Exception as error:
            # Not an outcome: a bug, or a path not built yet (ADR 0014).
            await feed.fail(error)
        else:
            await feed.end(result)


class _Drive[T: BaseModel]:
    """One Task run, from start to result."""

    def __init__(
        self,
        harness: Harness,
        environments: Environments,
        records: RecordStore,
        clock: Clock,
        task_run_id: TaskRunId,
        request: TaskRunRequest[T],
        feed: _Feed[T],
    ) -> None:
        self.harness: Harness = harness
        self.environments: Environments = environments
        self.records: RecordStore = records
        self.clock: Clock = clock
        self.id: TaskRunId = task_run_id
        self.request: TaskRunRequest[T] = request
        self.feed: _Feed[T] = feed
        self.seq: int = 0

    async def emit(self, event: TaskRunEvent) -> None:
        await self.feed.emit(event)
        self.seq += 1

    async def run(self) -> TaskRunResult[T]:
        request = self.request
        if request.continuation is not None:
            # TODO(skeleton): resume the session or start from the Handover (ADR 0015).
            raise PathNotBuilt(None, "ADR 0015", "a follow-up Task run from a continuation")
        await self.records.create_task_run(self.id, request.brief)
        await self.emit(TaskRunStarted(task_run_id=self.id, seq=self.seq, at=self.clock.now()))

        # TODO(skeleton): one Attempt with the first Agent setup. Falling through to the next
        # one on any failure is ADR 0005.
        planned = request.agent_setups[0]
        setup = planned.agent_setup
        live = await self.harness.list_agent_setups()
        if setup not in [available.agent_setup for available in live]:
            raise PathNotBuilt(
                AttemptStatus.UNAVAILABLE,
                "ADR 0005, ADR 0017",
                "an Agent setup that is not on offer is skipped, unavailable if none could start",
            )
        estimate = await self.harness.corrected_estimate(setup, planned.estimate)
        # TODO(skeleton): check the estimate against the Quota, then wait or skip (ADR 0006).

        number = 1
        session_id = str(uuid4())
        handle = ResumeHandle(agent_setup=setup, session_id=session_id)
        transcript_id = f"{self.id}/{number}"
        started_at = self.clock.now()
        attempt = Attempt(
            number=number,
            agent_setup=setup,
            status=AttemptStatus.RUNNING,
            estimate=estimate,
            limits=planned.limits,
            environment=request.environment,
            resume_handle=handle,
            transcript_id=transcript_id,
        )
        await self.records.write_attempt(self.id, attempt)
        self.feed.status = Running(attempt=number)
        await self.emit(
            AttemptStarted(
                task_run_id=self.id, seq=self.seq, at=self.clock.now(), number=1, agent_setup=setup
            )
        )

        session = self.harness.start(
            setup,
            request.environment,
            instructions(request.brief),
            envelope_schema(request.output_schema),
            session_id,
        )
        usage = Usage()
        async for event in session.events():
            await self.records.append_transcript(transcript_id, event.model_dump(mode="json"))
            match event:
                case Activity(kind=kind, text=text):
                    await self.emit(
                        AgentActivity(
                            task_run_id=self.id,
                            seq=self.seq,
                            at=self.clock.now(),
                            kind=kind,
                            text=text,
                        )
                    )
                case UsageReported():
                    usage = Usage(
                        duration=self.clock.now() - started_at,
                        input_tokens=event.input_tokens,
                        output_tokens=event.output_tokens,
                        cost=event.cost,
                    )
                    await self.emit(
                        UsageUpdated(
                            task_run_id=self.id, seq=self.seq, at=self.clock.now(), usage=usage
                        )
                    )
                    if _over(planned.limits, usage):
                        raise PathNotBuilt(
                            AttemptStatus.LIMIT_REACHED,
                            "ADR 0010, ADR 0017",
                            "an Attempt over its Limits hands over and falls through",
                        )
                case QuotaObserved():
                    # TODO(skeleton): keep the Quota the harness reports (ADR 0006).
                    pass

        match await session.wait():
            case CouldNotStart(reason=reason):
                raise PathNotBuilt(
                    AttemptStatus.UNAVAILABLE,
                    "ADR 0005",
                    f"an Agent setup that could not start falls through ({reason})",
                )
            case Crashed(exit_code=exit_code):
                raise PathNotBuilt(
                    AttemptStatus.FAILED,
                    "ADR 0005, ADR 0010",
                    f"a crashed Attempt falls through, with its transcript (exit {exit_code})",
                )
            case Finished(envelope=raw, final_message=final_message):
                pass

        try:
            envelope = Envelope.model_validate(raw)
        except ValidationError as error:
            raise _failed(f"an envelope that does not match its schema ({error.error_count()})")
        match envelope.outcome:
            case "needs_input":
                raise PathNotBuilt(Outcome.NEEDS_INPUT, "ADR 0002", "an agent that needs input")
            case "gave_up":
                raise PathNotBuilt(
                    AttemptStatus.GAVE_UP, "ADR 0017", "an agent that gave up falls through"
                )
            case "done":
                pass
        try:
            answer = request.output_schema.model_validate(envelope.answer)
        except ValidationError as error:
            raise _failed(f"an answer that does not match its model ({error.error_count()})")
        _check_evidence(request.brief, envelope.evidence)
        if any(c.verified_by is VerifiedBy.HUMAN for c in request.brief.acceptance_criteria):
            raise PathNotBuilt(
                Outcome.AWAITING_VERIFICATION,
                "ADR 0016",
                "criteria marked for a human wait for a verdict",
            )

        changed_files = await self.environments.changed_files(request.environment)
        usage = usage.model_copy(update={"duration": self.clock.now() - started_at})
        await self.harness.learn_from_attempt(setup, estimate, usage)
        attempt = attempt.model_copy(
            update={
                "status": AttemptStatus.DONE,
                "final_message": final_message,
                "usage": usage,
                "changed_files": changed_files,
            }
        )
        await self.records.write_attempt(self.id, attempt)
        await self.emit(
            AttemptEnded(task_run_id=self.id, seq=self.seq, at=self.clock.now(), attempt=attempt)
        )
        done_model = cast(type[Done[T]], Done.__class_getitem__(request.output_schema))
        result = done_model(
            task_run_id=self.id,
            attempts=[attempt],
            resume_handle=handle,
            environment=request.environment,
            answer=answer,
            evidence=envelope.evidence,
            assumptions=envelope.assumptions,
        )
        await self.records.finish_task_run(self.id, Outcome.DONE)
        await self.emit(
            TaskRunEnded(
                task_run_id=self.id, seq=self.seq, at=self.clock.now(), outcome=Outcome.DONE
            )
        )
        return result


def _over(limits: Limits, usage: Usage) -> bool:
    if limits.tokens is not None and usage.input_tokens + usage.output_tokens > limits.tokens:
        return True
    if limits.time is not None and usage.duration > limits.time:
        return True
    return limits.money is not None and usage.cost is not None and usage.cost > limits.money


def _failed(what: str) -> PathNotBuilt:
    return PathNotBuilt(
        AttemptStatus.FAILED, "ADR 0005", f"{what} fails the Attempt and falls through"
    )


def _check_evidence(brief: Brief, evidence: list[Evidence]) -> None:
    """Every criterion an agent checks needs evidence that is not left to a human (ADR 0010,
    ADR 0016). AIM checks coverage, not that the evidence is true."""
    criteria = brief.acceptance_criteria
    if any(e.criterion > len(criteria) for e in evidence):
        raise _failed("evidence for a criterion that does not exist")
    covered = {e.criterion for e in evidence if e.kind is not EvidenceKind.HUMAN}
    left_to_human = {e.criterion for e in evidence if e.kind is EvidenceKind.HUMAN}
    for number, criterion in enumerate(criteria, start=1):
        if criterion.verified_by is VerifiedBy.HUMAN:
            continue
        if number in left_to_human:
            raise _failed("an agent's criterion left to a human")
        if number not in covered:
            raise _failed("a criterion without evidence")
