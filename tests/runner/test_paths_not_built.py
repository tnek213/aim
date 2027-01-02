"""The runner paths the walking skeleton leaves out, each with the behaviour it will have.

Each test fails today only because the runner raises PathNotBuilt. Once a ticket builds a path,
its test passes, strict xfail turns that into a failure, and the mark must go.
"""

import asyncio
import functools
from collections.abc import Callable
from pathlib import PurePosixPath

import pytest
from rig import Rig, RigFor, run

from aim.runner import (
    AgentActivity,
    AttemptStatus,
    AwaitingVerification,
    Cancelled,
    Continuation,
    Done,
    EvidenceKind,
    Handover,
    LimitReached,
    Limits,
    NeedsInput,
    Outcome,
    PathNotBuilt,
    PlannedSetup,
    ResumeHandle,
    StartedOver,
    Summary,
    TaskRunResult,
    Verdict,
)
from aim.runner.adapters.process_harness import FAKE_SETUP


def not_built[**P](
    will_return: Outcome | AttemptStatus | None, about: str
) -> Callable[[Callable[P, None]], Callable[P, None]]:
    """Strict xfail for a path not built yet. The test only counts as expected while the
    PathNotBuilt it meets is the one for this path: what it will return, and a phrase of what
    it is about. Any other failure fails the test."""

    def mark(test: Callable[P, None]) -> Callable[P, None]:
        @functools.wraps(test)
        def checked(*args: P.args, **kwargs: P.kwargs) -> None:
            try:
                test(*args, **kwargs)
            except PathNotBuilt as error:
                if error.will_return != will_return or about not in str(error):
                    pytest.fail(f"met another path not built: {error}")
                raise

        return pytest.mark.xfail(strict=True, raises=PathNotBuilt, reason="TODO(skeleton)")(checked)

    return mark


def result_of(rig: Rig) -> TaskRunResult[Summary]:
    async def scenario() -> TaskRunResult[Summary]:
        return await rig.runner.start(rig.request()).result()

    return run(scenario)


@not_built(Outcome.NEEDS_INPUT, "needs input")
def test_an_agent_that_needs_input_asks_with_a_handover(rig_for: RigFor) -> None:
    rig = rig_for([(FAKE_SETUP, "needs_input")])

    result = result_of(rig)

    assert isinstance(result, NeedsInput)
    assert result.question == "Should hello.txt end with a newline?"
    assert result.handover is not None
    assert result.handover.changed_files == [PurePosixPath("hello.txt")]


@not_built(AttemptStatus.LIMIT_REACHED, "Limits")
def test_an_attempt_over_its_limits_reaches_them(rig_for: RigFor) -> None:
    rig = rig_for([(FAKE_SETUP, "happy")])
    planned = [PlannedSetup(agent_setup=FAKE_SETUP, limits=Limits(tokens=1000))]

    async def scenario() -> TaskRunResult[Summary]:
        return await rig.runner.start(rig.request(planned=planned)).result()

    result = run(scenario)

    assert isinstance(result, LimitReached)
    assert [a.status for a in result.attempts] == [AttemptStatus.LIMIT_REACHED]


@not_built(Outcome.AWAITING_VERIFICATION, "verdict")
def test_criteria_for_a_human_await_verification(rig_for: RigFor) -> None:
    rig = rig_for([(FAKE_SETUP, "human_criterion")])

    async def scenario() -> TaskRunResult[Summary]:
        request = rig.request(human_criterion="The greeting feels friendly")
        return await rig.runner.start(request).result()

    result = run(scenario)

    assert isinstance(result, AwaitingVerification)
    assert [e.kind for e in result.evidence] == [EvidenceKind.COMMAND, EvidenceKind.HUMAN]


@not_built(None, "starts over")
def test_an_agent_that_starts_over_gets_a_fresh_environment(rig_for: RigFor) -> None:
    rig = rig_for([(FAKE_SETUP, "start_over")])

    async def scenario() -> list[StartedOver]:
        task_run = rig.runner.start(rig.request())
        return [e async for e in task_run.events() if isinstance(e, StartedOver)]

    started_over = run(scenario)

    assert started_over
    assert started_over[0].environment != rig.environment


@not_built(Outcome.CANCELLED, "cancelling")
def test_a_cancelled_task_run_ends_cancelled(rig_for: RigFor) -> None:
    rig = rig_for([(FAKE_SETUP, "slow")])

    async def scenario() -> TaskRunResult[Summary]:
        task_run = rig.runner.start(rig.request())
        async for event in task_run.events():
            if isinstance(event, AgentActivity):
                break
        await task_run.cancel()
        return await asyncio.wait_for(task_run.result(), timeout=10)

    result = run(scenario)

    assert isinstance(result, Cancelled)
    assert [a.status for a in result.attempts] == [AttemptStatus.CANCELLED]


@not_built(None, "continuation")
def test_a_follow_up_resumes_the_session_with_the_replies(rig_for: RigFor) -> None:
    rig = rig_for([(FAKE_SETUP, "happy")])
    handle = ResumeHandle(agent_setup=FAKE_SETUP, session_id="an earlier session")
    handover = Handover(
        did="Wrote hello.txt.",
        approach_still_right=True,
        problems="A criterion was rejected.",
        next_step="Fix the greeting.",
    )
    continuation = Continuation(
        handover=handover,
        human_replies=[Verdict(criterion=1, accepted=False, feedback="Say hi, not hello.")],
        resume_handle=handle,
    )

    async def scenario() -> TaskRunResult[Summary]:
        request = rig.request().model_copy(update={"continuation": continuation})
        return await rig.runner.start(request).result()

    result = run(scenario)

    assert isinstance(result, Done)
    assert result.attempts[0].resume_handle == handle
