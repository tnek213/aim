"""The runner paths the walking skeleton leaves out, each with the behaviour it will have.

Each test fails today only because the runner raises PathNotBuilt. Once a ticket builds a path,
its test passes, strict xfail turns that into a failure, and the mark must go.
"""

import asyncio
import functools
from collections.abc import Callable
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
    Outcome,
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


@not_built(AttemptStatus.FAILED, "crashed")
def test_a_crash_with_no_setup_left_fails(rig_for: RigFor) -> None:
    rig = rig_for([(FAKE_SETUP, "crash")])

    result = result_of(rig)

    assert isinstance(result, Failed)
    [attempt] = result.attempts
    assert attempt.status is AttemptStatus.FAILED
    assert result.handover is None


@not_built(AttemptStatus.FAILED, "crashed")
def test_a_crash_falls_through_to_the_next_setup(rig_for: RigFor) -> None:
    rig = rig_for([(FAKE_SETUP, "crash"), (OTHER_SETUP, "happy")])

    async def scenario() -> TaskRunResult[Summary]:
        return await rig.runner.start(rig.request(FAKE_SETUP, OTHER_SETUP)).result()

    result = run(scenario)

    assert isinstance(result, Done)
    assert [a.status for a in result.attempts] == [AttemptStatus.FAILED, AttemptStatus.DONE]


@not_built(AttemptStatus.UNAVAILABLE, "could not start")
def test_a_setup_that_cannot_start_falls_through(rig_for: RigFor) -> None:
    rig = rig_for([(FAKE_SETUP, "bad_model"), (OTHER_SETUP, "happy")])

    async def scenario() -> TaskRunResult[Summary]:
        return await rig.runner.start(rig.request(FAKE_SETUP, OTHER_SETUP)).result()

    result = run(scenario)

    assert isinstance(result, Done)
    assert [a.status for a in result.attempts] == [AttemptStatus.UNAVAILABLE, AttemptStatus.DONE]


@not_built(AttemptStatus.UNAVAILABLE, "could not start")
def test_no_setup_that_could_start_is_unavailable(rig_for: RigFor) -> None:
    rig = rig_for([(FAKE_SETUP, "bad_model")])

    result = result_of(rig)

    assert isinstance(result, Unavailable)


@not_built(AttemptStatus.UNAVAILABLE, "not on offer")
def test_a_setup_that_is_not_on_offer_is_skipped(rig_for: RigFor) -> None:
    rig = rig_for([(OTHER_SETUP, "happy")])

    async def scenario() -> TaskRunResult[Summary]:
        return await rig.runner.start(rig.request(FAKE_SETUP, OTHER_SETUP)).result()

    result = run(scenario)

    assert isinstance(result, Done)
    assert [a.status for a in result.attempts] == [AttemptStatus.UNAVAILABLE, AttemptStatus.DONE]


@not_built(Outcome.NEEDS_INPUT, "needs input")
def test_an_agent_that_needs_input_asks_with_a_handover(rig_for: RigFor) -> None:
    rig = rig_for([(FAKE_SETUP, "needs_input")])

    result = result_of(rig)

    assert isinstance(result, NeedsInput)
    assert result.question == "Should hello.txt end with a newline?"
    assert result.handover is not None
    assert result.handover.changed_files == [PurePosixPath("hello.txt")]


@not_built(AttemptStatus.GAVE_UP, "gave up")
def test_giving_up_with_no_setup_left_gives_up(rig_for: RigFor) -> None:
    rig = rig_for([(FAKE_SETUP, "gave_up")])

    result = result_of(rig)

    assert isinstance(result, GaveUp)
    assert result.handover is not None


@not_built(AttemptStatus.LIMIT_REACHED, "Limits")
def test_an_attempt_over_its_limits_reaches_them(rig_for: RigFor) -> None:
    rig = rig_for([(FAKE_SETUP, "happy")])
    planned = [PlannedSetup(agent_setup=FAKE_SETUP, limits=Limits(tokens=1000))]

    async def scenario() -> TaskRunResult[Summary]:
        return await rig.runner.start(rig.request(planned=planned)).result()

    result = run(scenario)

    assert isinstance(result, LimitReached)
    assert [a.status for a in result.attempts] == [AttemptStatus.LIMIT_REACHED]


@not_built(AttemptStatus.FAILED, "without evidence")
def test_done_without_evidence_fails_the_attempt(rig_for: RigFor) -> None:
    rig = rig_for([(FAKE_SETUP, "no_evidence")])

    result = result_of(rig)

    assert isinstance(result, Failed)
    assert [a.status for a in result.attempts] == [AttemptStatus.FAILED]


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


def failed_attempt_with(rig: Rig) -> None:
    result = result_of(rig)

    assert isinstance(result, Failed)
    assert [a.status for a in result.attempts] == [AttemptStatus.FAILED]


@not_built(AttemptStatus.FAILED, "envelope that does not match")
def test_an_envelope_that_does_not_match_fails_the_attempt(rig_for: RigFor) -> None:
    failed_attempt_with(rig_for([(FAKE_SETUP, "bad_envelope")]))


@not_built(AttemptStatus.FAILED, "answer that does not match")
def test_an_answer_that_does_not_match_fails_the_attempt(rig_for: RigFor) -> None:
    failed_attempt_with(rig_for([(FAKE_SETUP, "bad_answer")]))


@not_built(AttemptStatus.FAILED, "does not exist")
def test_evidence_for_an_unknown_criterion_fails_the_attempt(rig_for: RigFor) -> None:
    failed_attempt_with(rig_for([(FAKE_SETUP, "unknown_criterion")]))


@not_built(AttemptStatus.FAILED, "left to a human")
def test_an_agent_criterion_left_to_a_human_fails_the_attempt(rig_for: RigFor) -> None:
    failed_attempt_with(rig_for([(FAKE_SETUP, "left_to_human")]))


@not_built(AttemptStatus.FAILED, "crashed")
def test_reporting_done_then_exiting_with_an_error_fails(rig_for: RigFor) -> None:
    failed_attempt_with(rig_for([(FAKE_SETUP, "finished_then_crash")]))
