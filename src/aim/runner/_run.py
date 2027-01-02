"""The runner's logic. A Task run tries its Agent setups in order and falls through on any
failure (ADR 0005). Paths not built yet raise PathNotBuilt, naming what they will return."""

import asyncio
from collections.abc import AsyncIterator, Callable
from dataclasses import dataclass
from datetime import datetime
from typing import TypedDict, cast
from uuid import uuid4

from pydantic import BaseModel, ValidationError

from aim.runner._envelope import AgentHandover, Envelope, envelope_schema, instructions
from aim.runner._errors import InvalidTaskRunRequest, PathNotBuilt
from aim.runner._events import (
    AgentActivity,
    AttemptEnded,
    AttemptSkipped,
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
from aim.runner._request import Brief, PlannedSetup, TaskRunRequest, VerifiedBy
from aim.runner._result import (
    Attempt,
    AttemptStatus,
    AwaitingVerification,
    Done,
    Evidence,
    EvidenceKind,
    Failed,
    GaveUp,
    Handover,
    LimitReached,
    NeedsInput,
    Outcome,
    TaskRunId,
    TaskRunResult,
    Unavailable,
    Usage,
)
from aim.runner._setups import AgentSetup, AvailableAgentSetup, Estimate, Limits, ResumeHandle
from aim.runner.ports import (
    Activity,
    AgentSession,
    Clock,
    CouldNotStart,
    Crashed,
    Environments,
    Finished,
    Harness,
    HarnessExit,
    QuotaObserved,
    RecordStore,
    UsageReported,
)


class _Stamp(TypedDict):
    """The fields every event carries."""

    task_run_id: TaskRunId
    seq: int
    at: datetime


class _Feed[T: BaseModel]:
    """What the runner writes as a Task run goes and its handle reads."""

    def __init__(self, task_run_id: TaskRunId) -> None:
        self.task_run_id: TaskRunId = task_run_id
        self.events: list[TaskRunEvent] = []
        self.status: TaskRunStatus = Running(attempt=None)
        self.result: TaskRunResult[T] | None = None
        self.error: Exception | None = None
        self.finished: asyncio.Event = asyncio.Event()
        self.changed: asyncio.Condition = asyncio.Condition()

    async def emit(self, at: datetime, make: Callable[[_Stamp], TaskRunEvent]) -> None:
        """Adds the event `make` builds, numbered in order."""
        async with self.changed:
            stamp = _Stamp(task_run_id=self.task_run_id, seq=len(self.events), at=at)
            self.events.append(make(stamp))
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

    def __init__(self, feed: _Feed[T]) -> None:
        self._feed: _Feed[T] = feed

    @property
    def id(self) -> TaskRunId:
        return self._feed.task_run_id

    @property
    def status(self) -> TaskRunStatus:
        return self._feed.status

    async def events(self, after: int = -1) -> AsyncIterator[TaskRunEvent]:
        """Every event from the first, or those after seq `after`, then the new ones as they
        come. Ends after the last one, and raises the runner's error if it errored."""
        feed = self._feed
        if after < -1:
            raise ValueError(f"after must be -1 or a seq, not {after}")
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


@dataclass(frozen=True)
class _Ports:
    harness: Harness
    environments: Environments
    records: RecordStore
    clock: Clock


class AgentRunner:
    """Gets a Task run done (ADR 0002). Each front end builds one with its adapters."""

    def __init__(
        self, *, harness: Harness, environments: Environments, records: RecordStore, clock: Clock
    ) -> None:
        self._ports: _Ports = _Ports(harness, environments, records, clock)
        self._running: set[asyncio.Task[None]] = set()

    async def list_agent_setups(self) -> list[AvailableAgentSetup]:
        return await self._ports.harness.list_agent_setups()

    async def corrected_estimate(self, setup: AgentSetup, estimate: Estimate) -> Estimate:
        """For the Planner, which never reaches the Harness port itself (ADR 0014)."""
        return await self._ports.harness.corrected_estimate(setup, estimate)

    def start[T: BaseModel](self, request: TaskRunRequest[T]) -> TaskRun[T]:
        """Checks the request and starts the Task run. Call it with an event loop running."""
        if not request.agent_setups:
            raise InvalidTaskRunRequest("a task run needs at least one agent setup")
        feed: _Feed[T] = _Feed(uuid4())
        task = asyncio.create_task(_Drive(self._ports, request, feed).run())
        self._running.add(task)
        task.add_done_callback(self._running.discard)
        return TaskRun(feed)


class _FallThrough(Exception):
    """An Attempt that ended without the Task run ending: the next Agent setup gets a turn
    (ADR 0005)."""

    def __init__(
        self, status: AttemptStatus, reason: str, handover: AgentHandover | None = None
    ) -> None:
        super().__init__(reason)
        self.status: AttemptStatus = status
        self.reason: str = reason
        self.handover: AgentHandover | None = handover


class _NeedsInput(Exception):
    """An Agent that needs input: the Task run ends at once and the remaining Agent setups get
    no Attempt (ADR 0021)."""

    def __init__(self, question: str, handover: AgentHandover | None) -> None:
        super().__init__(question)
        self.question: str = question
        self.handover: AgentHandover | None = handover


class _Drive[T: BaseModel]:
    """One Task run, from start to result."""

    def __init__(self, ports: _Ports, request: TaskRunRequest[T], feed: _Feed[T]) -> None:
        self.ports: _Ports = ports
        self.request: TaskRunRequest[T] = request
        self.feed: _Feed[T] = feed
        self.id: TaskRunId = feed.task_run_id
        self.attempt: Attempt | None = None
        self.attempts: list[Attempt] = []
        self.handover: Handover | None = None
        self.ran_before: bool = False
        self.handover_to_weigh: Handover | None = None

    async def emit(self, make: Callable[[_Stamp], TaskRunEvent]) -> None:
        await self.feed.emit(self.ports.clock.now(), make)

    async def run(self) -> None:
        try:
            result = await self.task_run()
        except Exception as error:
            # Not an outcome: a bug, or a path not built yet (ADR 0014).
            try:
                await self.record_error(error)
            except Exception as recording:
                error.add_note(f"recording this error failed too: {recording!r}")
            await self.feed.fail(error)
        else:
            await self.feed.end(result)

    async def record_error(self, error: Exception) -> None:
        records = self.ports.records
        if await records.get_task_run(self.id) is None:
            return
        if self.attempt is not None and self.attempt.status is AttemptStatus.RUNNING:
            failed = self.attempt.model_copy(
                update={"status": AttemptStatus.FAILED, "reason": str(error)}
            )
            await records.write_attempt(self.id, failed)
        await records.record_error(self.id, str(error))

    async def task_run(self) -> TaskRunResult[T]:
        request = self.request
        if request.continuation is not None:
            # TODO(skeleton): resume the session or start from the Handover (ADR 0015).
            raise PathNotBuilt(None, "ADR 0015", "a follow-up Task run from a continuation")
        await self.ports.records.create_task_run(self.id, request.brief)
        await self.emit(lambda stamp: TaskRunStarted(**stamp))
        for number, planned in enumerate(request.agent_setups, start=1):
            if not await self.on_offer(planned):
                await self.skip(number, planned)
                continue
            result = await self.try_setup(number, planned)
            if result is not None:
                return result
        return await self.no_setup_left()

    async def on_offer(self, planned: PlannedSetup) -> bool:
        live = await self.ports.harness.list_agent_setups()
        return planned.agent_setup in [available.agent_setup for available in live]

    async def skip(self, number: int, planned: PlannedSetup) -> None:
        """Records an Agent setup that is not on offer as an Attempt that never started."""
        status = AttemptStatus.UNAVAILABLE
        skipped = Attempt(
            number=number,
            agent_setup=planned.agent_setup,
            status=status,
            reason="the agent setup is not on offer",
            estimate=planned.estimate,
            limits=planned.limits,
            environment=self.request.environment,
            transcript_id=f"{self.id}/{number}",
        )
        self.attempts.append(skipped)
        await self.ports.records.write_attempt(self.id, skipped)
        await self.emit(lambda stamp: AttemptSkipped(**stamp, number=number, status=status))

    async def try_setup(self, number: int, planned: PlannedSetup) -> TaskRunResult[T] | None:
        """One Attempt with the Agent setup. Returns the result if it ends the Task run, or
        None to fall through to the next one."""
        request = self.request
        # TODO(skeleton): check the estimate against the Quota, then wait or skip (ADR 0006).
        estimate = await self.ports.harness.corrected_estimate(
            planned.agent_setup, planned.estimate
        )
        attempt, handle = await self.start_attempt(number, planned, estimate)
        session = self.ports.harness.start(
            planned.agent_setup,
            request.environment,
            instructions(request.brief, self.handover_to_weigh, later=self.ran_before),
            envelope_schema(request.output_schema),
            handle.session_id,
        )
        try:
            usage = await self.follow(session, attempt, planned.limits)
            ended = await session.wait()
        finally:
            await session.close()
        try:
            finished = _read_exit(ended)
            envelope = self.read_envelope(finished)
            answer = self.read_answer(envelope)
        except _FallThrough as fall:
            _ = await self.end_attempt(attempt, fall, usage, ended)
            return None
        except _NeedsInput as need:
            return await self.end_needing_input(attempt, need, usage, ended)
        return await self.finish(attempt, usage, finished, envelope, answer)

    async def start_attempt(
        self, number: int, planned: PlannedSetup, estimate: Estimate
    ) -> tuple[Attempt, ResumeHandle]:
        setup = planned.agent_setup
        # Picked before the agent starts, so even a crash leaves a handle (ADR 0015).
        handle = ResumeHandle(agent_setup=setup, session_id=str(uuid4()))
        self.attempt = Attempt(
            number=number,
            agent_setup=setup,
            status=AttemptStatus.RUNNING,
            estimate=estimate,
            limits=planned.limits,
            environment=self.request.environment,
            resume_handle=handle,
            transcript_id=f"{self.id}/{number}",
        )
        await self.ports.records.write_attempt(self.id, self.attempt)
        self.feed.status = Running(attempt=number)
        await self.emit(lambda stamp: AttemptStarted(**stamp, number=number, agent_setup=setup))
        return self.attempt, handle

    async def follow(self, session: AgentSession, attempt: Attempt, limits: Limits) -> Usage:
        """Passes the agent's events on until it ends. Returns the Attempt's usage."""
        started_at = self.ports.clock.now()
        usage = Usage()
        async for event in session.events():
            await self.ports.records.append_transcript(
                attempt.transcript_id, event.model_dump(mode="json")
            )
            match event:
                case Activity():
                    await self.emit(
                        lambda stamp, e=event: AgentActivity(**stamp, kind=e.kind, text=e.text)
                    )
                case UsageReported():
                    usage = Usage(
                        duration=self.ports.clock.now() - started_at,
                        input_tokens=event.input_tokens,
                        output_tokens=event.output_tokens,
                        cost=event.cost,
                    )
                    await self.emit(lambda stamp, u=usage: UsageUpdated(**stamp, usage=u))
                    if _over(limits, usage):
                        raise PathNotBuilt(
                            AttemptStatus.LIMIT_REACHED,
                            "ADR 0010, ADR 0017",
                            "an Attempt over its Limits hands over and falls through",
                        )
                case QuotaObserved():
                    # TODO(skeleton): keep the Quota the harness reports (ADR 0006).
                    pass
        return usage.model_copy(update={"duration": self.ports.clock.now() - started_at})

    def read_envelope(self, finished: Finished) -> Envelope:
        try:
            envelope = Envelope.model_validate(finished.envelope)
        except ValidationError as error:
            raise _FallThrough(
                AttemptStatus.FAILED,
                f"the envelope does not match its schema ({error.error_count()} errors)",
            ) from error
        match envelope.outcome:
            case "needs_input":
                if envelope.question is None:
                    raise _FallThrough(
                        AttemptStatus.FAILED, "the agent needs input but asked no question"
                    )
                raise _NeedsInput(envelope.question, envelope.handover)
            case "gave_up":
                raise _FallThrough(AttemptStatus.GAVE_UP, "the agent gave up", envelope.handover)
            case "start_over":
                # TODO(skeleton): a fresh Environment and a new agent in the same Attempt, at
                # most 3 times (ADR 0009).
                raise PathNotBuilt(None, "ADR 0009", "an agent that starts over")
            case "done":
                return envelope

    def read_answer(self, envelope: Envelope) -> T:
        request = self.request
        try:
            answer = request.output_schema.model_validate(envelope.answer)
        except ValidationError as error:
            raise _FallThrough(
                AttemptStatus.FAILED,
                f"the answer does not match its model ({error.error_count()} errors)",
            ) from error
        _check_evidence(request.brief, envelope.evidence)
        return answer

    async def end_attempt(
        self, attempt: Attempt, fall: _FallThrough, usage: Usage, ended: HarnessExit
    ) -> Handover | None:
        """Records an Attempt that ended without an answer. Returns its Handover, if it left
        one, with the changed files the runner listed."""
        ports = self.ports
        changed_files = await ports.environments.changed_files(self.request.environment)
        if not isinstance(ended, CouldNotStart):
            await ports.harness.learn_from_attempt(attempt.agent_setup, attempt.estimate, usage)
        handover = None
        if fall.handover is not None:
            handover = fall.handover.with_changed_files(changed_files)
            self.handover = handover
        if not isinstance(ended, CouldNotStart):
            self.ran_before = True
            self.handover_to_weigh = handover
        final_message = ended.final_message if isinstance(ended, Finished) else None
        await self.record_ended(
            attempt.model_copy(
                update={
                    "status": fall.status,
                    "reason": fall.reason,
                    "final_message": final_message,
                    "usage": usage,
                    "changed_files": changed_files,
                }
            )
        )
        return handover

    async def end_needing_input(
        self, attempt: Attempt, need: _NeedsInput, usage: Usage, ended: HarnessExit
    ) -> TaskRunResult[T]:
        """Ends the Task run at once with the Agent's question (ADR 0021)."""
        ended_as = _FallThrough(AttemptStatus.NEEDS_INPUT, "the agent needs input", need.handover)
        handover = await self.end_attempt(attempt, ended_as, usage, ended)
        result = NeedsInput(
            task_run_id=self.id,
            attempts=self.attempts,
            resume_handle=attempt.resume_handle,
            environment=self.request.environment,
            question=need.question,
            handover=handover,
        )
        return await self.end_task_run(result)

    async def end_task_run(self, result: TaskRunResult[T]) -> TaskRunResult[T]:
        await self.ports.records.finish_task_run(self.id, result.outcome)
        await self.emit(lambda stamp: TaskRunEnded(**stamp, outcome=result.outcome))
        return result

    async def record_ended(self, attempt: Attempt) -> None:
        self.attempt = attempt
        self.attempts.append(attempt)
        await self.ports.records.write_attempt(self.id, attempt)
        await self.emit(lambda stamp: AttemptEnded(**stamp, attempt=attempt))

    async def no_setup_left(self) -> TaskRunResult[T]:
        """Ends with the outcome that names the cheapest way on (ADR 0017)."""
        request = self.request
        attempts = self.attempts
        last_handle = attempts[-1].resume_handle
        outcome = _way_on(attempts)
        result: TaskRunResult[T]
        match outcome:
            case Outcome.UNAVAILABLE:
                result = Unavailable(
                    task_run_id=self.id,
                    attempts=attempts,
                    resume_handle=last_handle,
                    environment=request.environment,
                )
            case Outcome.LIMIT_REACHED:
                result = LimitReached(
                    task_run_id=self.id,
                    attempts=attempts,
                    resume_handle=last_handle,
                    environment=request.environment,
                    handover=self.handover,
                )
            case Outcome.GAVE_UP:
                result = GaveUp(
                    task_run_id=self.id,
                    attempts=attempts,
                    resume_handle=last_handle,
                    environment=request.environment,
                    handover=self.handover,
                )
            case _:
                result = Failed(
                    task_run_id=self.id,
                    attempts=attempts,
                    resume_handle=last_handle,
                    environment=request.environment,
                    handover=self.handover,
                )
        return await self.end_task_run(result)

    async def finish(
        self, attempt: Attempt, usage: Usage, finished: Finished, envelope: Envelope, answer: T
    ) -> TaskRunResult[T]:
        request = self.request
        ports = self.ports
        changed_files = await ports.environments.changed_files(request.environment)
        await ports.harness.learn_from_attempt(attempt.agent_setup, attempt.estimate, usage)
        done = attempt.model_copy(
            update={
                "status": AttemptStatus.DONE,
                "final_message": finished.final_message,
                "usage": usage,
                "changed_files": changed_files,
            }
        )
        await self.record_ended(done)
        criteria = request.brief.acceptance_criteria
        # Criteria marked for a human leave the work waiting for a verdict, not done (ADR 0016).
        result_model = (
            cast(
                type[AwaitingVerification[T]],
                AwaitingVerification.__class_getitem__(request.output_schema),
            )
            if any(c.verified_by is VerifiedBy.HUMAN for c in criteria)
            else cast(type[Done[T]], Done.__class_getitem__(request.output_schema))
        )
        result = result_model(
            task_run_id=self.id,
            attempts=self.attempts,
            resume_handle=done.resume_handle,
            environment=request.environment,
            answer=answer,
            evidence=envelope.evidence,
            assumptions=envelope.assumptions,
        )
        return await self.end_task_run(result)


_NEVER_STARTED = (AttemptStatus.UNAVAILABLE, AttemptStatus.NOT_ENOUGH_QUOTA)


def _way_on(attempts: list[Attempt]) -> Outcome:
    """Limit reached if any Attempt reached its Limits, else gave up if every agent that ran
    gave up, else failed. Unavailable if no agent ran (ADR 0017)."""
    ran = [a.status for a in attempts if a.status not in _NEVER_STARTED]
    if not ran:
        return Outcome.UNAVAILABLE
    if AttemptStatus.LIMIT_REACHED in ran:
        return Outcome.LIMIT_REACHED
    if all(status is AttemptStatus.GAVE_UP for status in ran):
        return Outcome.GAVE_UP
    return Outcome.FAILED


def _read_exit(ended: HarnessExit) -> Finished:
    match ended:
        case CouldNotStart(reason=reason):
            raise _FallThrough(AttemptStatus.UNAVAILABLE, f"the harness could not start: {reason}")
        case Crashed(exit_code=exit_code, stderr_tail=stderr_tail):
            tail = stderr_tail.strip().splitlines()
            last_line = f": {tail[-1]}" if tail else ""
            raise _FallThrough(
                AttemptStatus.FAILED, f"the agent crashed with exit code {exit_code}{last_line}"
            )
        case Finished() as finished:
            return finished


def _over(limits: Limits, usage: Usage) -> bool:
    if limits.tokens is not None and usage.input_tokens + usage.output_tokens > limits.tokens:
        return True
    if limits.time is not None and usage.duration > limits.time:
        return True
    return limits.money is not None and usage.cost is not None and usage.cost > limits.money


def _check_evidence(brief: Brief, evidence: list[Evidence]) -> None:
    """Every criterion an agent checks needs evidence that is not left to a human (ADR 0010,
    ADR 0016). AIM checks coverage, not that the evidence is true."""
    criteria = brief.acceptance_criteria
    if any(e.criterion > len(criteria) for e in evidence):
        raise _FallThrough(AttemptStatus.FAILED, "evidence for a criterion that does not exist")
    covered = {e.criterion for e in evidence if e.kind is not EvidenceKind.HUMAN}
    left_to_human = {e.criterion for e in evidence if e.kind is EvidenceKind.HUMAN}
    for number, criterion in enumerate(criteria, start=1):
        if criterion.verified_by is VerifiedBy.HUMAN:
            continue
        if number in left_to_human:
            raise _FallThrough(AttemptStatus.FAILED, "an agent's criterion left to a human")
        if number not in covered:
            raise _FallThrough(AttemptStatus.FAILED, f"no evidence for criterion {number}")
