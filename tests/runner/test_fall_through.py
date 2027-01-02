"""A Task run tries its Agent setups in order and falls through on any failure (ADR 0005), and
names the cheapest way on when none is left (ADR 0017)."""

from pathlib import PurePosixPath

import pytest
from rig import OTHER_SETUP, Rig, RigFor, run

from aim.runner import (
    AgentSetup,
    AttemptSkipped,
    AttemptStatus,
    Done,
    Failed,
    GaveUp,
    Outcome,
    Summary,
    TaskRunEvent,
    TaskRunResult,
    Unavailable,
)
from aim.runner.adapters.process_harness import FAKE_SETUP


def result_of(rig: Rig, *setups: AgentSetup) -> TaskRunResult[Summary]:
    async def scenario() -> TaskRunResult[Summary]:
        return await rig.runner.start(rig.request(*setups)).result()

    return run(scenario)


def test_a_crash_with_no_setup_left_fails(rig_for: RigFor) -> None:
    rig = rig_for([(FAKE_SETUP, "crash")])

    result = result_of(rig)

    assert isinstance(result, Failed)
    [attempt] = result.attempts
    assert attempt.status is AttemptStatus.FAILED
    assert attempt.reason is not None
    assert "exit code 1" in attempt.reason
    assert result.handover is None


def test_a_crash_falls_through_to_the_next_setup(rig_for: RigFor) -> None:
    rig = rig_for([(FAKE_SETUP, "crash"), (OTHER_SETUP, "happy")])

    result = result_of(rig, FAKE_SETUP, OTHER_SETUP)

    assert isinstance(result, Done)
    assert [a.status for a in result.attempts] == [AttemptStatus.FAILED, AttemptStatus.DONE]
    assert [a.number for a in result.attempts] == [1, 2]


def test_a_setup_that_cannot_start_falls_through(rig_for: RigFor) -> None:
    rig = rig_for([(FAKE_SETUP, "bad_model"), (OTHER_SETUP, "happy")])

    result = result_of(rig, FAKE_SETUP, OTHER_SETUP)

    assert isinstance(result, Done)
    assert [a.status for a in result.attempts] == [AttemptStatus.UNAVAILABLE, AttemptStatus.DONE]


def test_no_setup_that_could_start_is_unavailable(rig_for: RigFor) -> None:
    rig = rig_for([(FAKE_SETUP, "bad_model")])

    result = result_of(rig)

    assert isinstance(result, Unavailable)
    assert [a.status for a in result.attempts] == [AttemptStatus.UNAVAILABLE]


def test_a_setup_that_is_not_on_offer_is_skipped(rig_for: RigFor) -> None:
    rig = rig_for([(OTHER_SETUP, "happy")])

    async def scenario() -> tuple[TaskRunResult[Summary], list[TaskRunEvent]]:
        task_run = rig.runner.start(rig.request(FAKE_SETUP, OTHER_SETUP))
        events = [e async for e in task_run.events()]
        return await task_run.result(), events

    result, events = run(scenario)

    assert isinstance(result, Done)
    assert [a.status for a in result.attempts] == [AttemptStatus.UNAVAILABLE, AttemptStatus.DONE]
    skipped = [e for e in events if isinstance(e, AttemptSkipped)]
    assert [(e.number, e.status) for e in skipped] == [(1, AttemptStatus.UNAVAILABLE)]


def test_giving_up_with_no_setup_left_gives_up(rig_for: RigFor) -> None:
    rig = rig_for([(FAKE_SETUP, "gave_up")])

    result = result_of(rig)

    assert isinstance(result, GaveUp)
    assert [a.status for a in result.attempts] == [AttemptStatus.GAVE_UP]
    assert result.handover is not None
    assert result.handover.changed_files == [PurePosixPath("hello.txt")]


def test_a_gave_up_attempt_then_a_crash_fails(rig_for: RigFor) -> None:
    rig = rig_for([(FAKE_SETUP, "gave_up"), (OTHER_SETUP, "crash")])

    result = result_of(rig, FAKE_SETUP, OTHER_SETUP)

    assert isinstance(result, Failed)
    assert [a.status for a in result.attempts] == [AttemptStatus.GAVE_UP, AttemptStatus.FAILED]
    assert result.handover is not None


def test_a_setup_not_on_offer_then_giving_up_gives_up(rig_for: RigFor) -> None:
    rig = rig_for([(OTHER_SETUP, "gave_up")])

    result = result_of(rig, FAKE_SETUP, OTHER_SETUP)

    assert isinstance(result, GaveUp)


@pytest.mark.parametrize(
    ("script", "reason"),
    [
        ("bad_envelope", "envelope"),
        ("bad_answer", "answer"),
        ("no_evidence", "no evidence"),
        ("unknown_criterion", "does not exist"),
        ("left_to_human", "left to a human"),
        ("finished_then_crash", "crashed"),
    ],
)
def test_a_bad_report_fails_the_attempt(rig_for: RigFor, script: str, reason: str) -> None:
    rig = rig_for([(FAKE_SETUP, script)])

    result = result_of(rig)

    assert isinstance(result, Failed)
    [attempt] = result.attempts
    assert attempt.status is AttemptStatus.FAILED
    assert attempt.reason is not None
    assert reason in attempt.reason


def test_each_attempt_gets_its_own_resume_handle(rig_for: RigFor) -> None:
    rig = rig_for([(FAKE_SETUP, "crash"), (OTHER_SETUP, "happy")])

    result = result_of(rig, FAKE_SETUP, OTHER_SETUP)

    handles = [a.resume_handle for a in result.attempts]
    assert None not in handles
    assert len({h.session_id for h in handles if h is not None}) == 2
    assert result.resume_handle == handles[-1]


def test_records_and_events_show_each_attempt(rig_for: RigFor) -> None:
    rig = rig_for([(FAKE_SETUP, "crash"), (OTHER_SETUP, "gave_up")])

    async def scenario() -> None:
        task_run = rig.runner.start(rig.request(FAKE_SETUP, OTHER_SETUP))
        types = [e.type async for e in task_run.events()]
        assert types.count("attempt_ended") == 2
        assert types[-1] == "task_run_ended"
        record = await rig.records.get_task_run(task_run.id)
        assert record is not None
        assert [a.status for a in record.attempts] == [
            AttemptStatus.FAILED,
            AttemptStatus.GAVE_UP,
        ]
        assert record.outcome is Outcome.FAILED

    run(scenario)
