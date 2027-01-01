"""The runner paths the walking skeleton leaves out, each with the behaviour it will have.

Each test fails today only because the runner raises PathNotBuilt. Once a ticket builds a path,
its test passes, strict xfail turns that into a failure, and the mark must go.
"""

import asyncio
from pathlib import PurePosixPath

import pytest
from rig import OTHER_SETUP, Rig, RigFor, run

from aim.runner import (
    AgentActivity,
    AttemptStatus,
    AwaitingVerification,
    Cancelled,
    Continuation,
    Done,
    EvidenceKind,
    Failed,
    GaveUp,
    Handover,
    LimitReached,
    Limits,
    NeedsInput,
    PathNotBuilt,
    PlannedSetup,
    ResumeHandle,
    StartedOver,
    Summary,
    TaskRunResult,
    Unavailable,
    Verdict,
)
from aim.runner.adapters.process_harness import FAKE_SETUP

not_built = pytest.mark.xfail(strict=True, raises=PathNotBuilt, reason="TODO(skeleton)")


def result_of(rig: Rig) -> TaskRunResult[Summary]:
    async def scenario() -> TaskRunResult[Summary]:
        return await rig.runner.start(rig.request()).result()

    return run(scenario)


@not_built
def test_a_crash_with_no_setup_left_fails(rig_for: RigFor) -> None:
    rig = rig_for([(FAKE_SETUP, "crash")])

    result = result_of(rig)

    assert isinstance(result, Failed)
    [attempt] = result.attempts
    assert attempt.status is AttemptStatus.FAILED
    assert result.handover is None


@not_built
def test_a_crash_falls_through_to_the_next_setup(rig_for: RigFor) -> None:
    rig = rig_for([(FAKE_SETUP, "crash"), (OTHER_SETUP, "happy")])

    async def scenario() -> TaskRunResult[Summary]:
        return await rig.runner.start(rig.request(FAKE_SETUP, OTHER_SETUP)).result()

    result = run(scenario)

    assert isinstance(result, Done)
    assert [a.status for a in result.attempts] == [AttemptStatus.FAILED, AttemptStatus.DONE]


@not_built
def test_a_setup_that_cannot_start_falls_through(rig_for: RigFor) -> None:
    rig = rig_for([(FAKE_SETUP, "bad_model"), (OTHER_SETUP, "happy")])

    async def scenario() -> TaskRunResult[Summary]:
        return await rig.runner.start(rig.request(FAKE_SETUP, OTHER_SETUP)).result()

    result = run(scenario)

    assert isinstance(result, Done)
    assert [a.status for a in result.attempts] == [AttemptStatus.UNAVAILABLE, AttemptStatus.DONE]


@not_built
def test_no_setup_that_could_start_is_unavailable(rig_for: RigFor) -> None:
    rig = rig_for([(FAKE_SETUP, "bad_model")])

    result = result_of(rig)

    assert isinstance(result, Unavailable)


@not_built
def test_a_setup_that_is_not_on_offer_is_skipped(rig_for: RigFor) -> None:
    rig = rig_for([(OTHER_SETUP, "happy")])

    async def scenario() -> TaskRunResult[Summary]:
        return await rig.runner.start(rig.request(FAKE_SETUP, OTHER_SETUP)).result()

    result = run(scenario)

    assert isinstance(result, Done)
    assert [a.status for a in result.attempts] == [AttemptStatus.UNAVAILABLE, AttemptStatus.DONE]


@not_built
def test_an_agent_that_needs_input_asks_with_a_handover(rig_for: RigFor) -> None:
    rig = rig_for([(FAKE_SETUP, "needs_input")])

    result = result_of(rig)

    assert isinstance(result, NeedsInput)
    assert result.question == "Should hello.txt end with a newline?"
    assert result.handover is not None
    assert result.handover.changed_files == [PurePosixPath("hello.txt")]


@not_built
def test_giving_up_with_no_setup_left_gives_up(rig_for: RigFor) -> None:
    rig = rig_for([(FAKE_SETUP, "gave_up")])

    result = result_of(rig)

    assert isinstance(result, GaveUp)
    assert result.handover is not None


@not_built
def test_an_attempt_over_its_limits_reaches_them(rig_for: RigFor) -> None:
    rig = rig_for([(FAKE_SETUP, "happy")])
    planned = [PlannedSetup(agent_setup=FAKE_SETUP, limits=Limits(tokens=1000))]

    async def scenario() -> TaskRunResult[Summary]:
        return await rig.runner.start(rig.request(planned=planned)).result()

    result = run(scenario)

    assert isinstance(result, LimitReached)
    assert [a.status for a in result.attempts] == [AttemptStatus.LIMIT_REACHED]


@not_built
def test_done_without_evidence_fails_the_attempt(rig_for: RigFor) -> None:
    rig = rig_for([(FAKE_SETUP, "no_evidence")])

    result = result_of(rig)

    assert isinstance(result, Failed)
    assert [a.status for a in result.attempts] == [AttemptStatus.FAILED]


@not_built
def test_criteria_for_a_human_await_verification(rig_for: RigFor) -> None:
    rig = rig_for([(FAKE_SETUP, "human_criterion")])

    async def scenario() -> TaskRunResult[Summary]:
        request = rig.request(human_criterion="The greeting feels friendly")
        return await rig.runner.start(request).result()

    result = run(scenario)

    assert isinstance(result, AwaitingVerification)
    assert [e.kind for e in result.evidence] == [EvidenceKind.COMMAND, EvidenceKind.HUMAN]


@not_built
def test_an_agent_that_starts_over_gets_a_fresh_environment(rig_for: RigFor) -> None:
    rig = rig_for([(FAKE_SETUP, "start_over")])

    async def scenario() -> list[StartedOver]:
        task_run = rig.runner.start(rig.request())
        return [e async for e in task_run.events() if isinstance(e, StartedOver)]

    started_over = run(scenario)

    assert started_over
    assert started_over[0].environment != rig.environment


@not_built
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


@not_built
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
