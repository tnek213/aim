"""One Agent setup, one Attempt, done: the path the walking skeleton builds."""

from pathlib import PurePosixPath

import pytest
from rig import RigFor, run

from aim.runner import (
    AttemptStatus,
    Done,
    Ended,
    EvidenceKind,
    Outcome,
    Summary,
    TaskRunEvent,
    TaskRunResult,
)
from aim.runner.adapters.process_harness import FAKE_SETUP


def test_a_task_run_ends_done_with_the_answer_and_evidence(rig_for: RigFor) -> None:
    rig = rig_for([(FAKE_SETUP, "happy")])

    async def scenario() -> TaskRunResult[Summary]:
        return await rig.runner.start(rig.request()).result()

    result = run(scenario)

    assert isinstance(result, Done)

    assert "hello.txt" in result.answer.summary
    assert [(e.criterion, e.kind) for e in result.evidence] == [(1, EvidenceKind.COMMAND)]
    [attempt] = result.attempts
    assert attempt.status is AttemptStatus.DONE
    assert attempt.agent_setup == FAKE_SETUP
    assert attempt.usage.output_tokens == 463
    assert attempt.final_message is not None
    assert attempt.changed_files == [PurePosixPath("hello.txt")]
    assert result.resume_handle == attempt.resume_handle


def test_the_agent_works_in_the_environment(rig_for: RigFor) -> None:
    rig = rig_for([(FAKE_SETUP, "happy")])

    async def scenario() -> None:
        _ = await rig.runner.start(rig.request()).result()

    run(scenario)

    assert (rig.environment.path / "hello.txt").read_text() == "hi"


def test_events_tell_the_story_in_order(rig_for: RigFor) -> None:
    rig = rig_for([(FAKE_SETUP, "happy")])

    async def scenario() -> tuple[list[TaskRunEvent], list[TaskRunEvent]]:
        task_run = rig.runner.start(rig.request())
        live = [event async for event in task_run.events()]
        replayed = [event async for event in task_run.events(after=5)]
        return live, replayed

    live, replayed = run(scenario)

    assert [e.type for e in live] == [
        "task_run_started",
        "attempt_started",
        "agent_activity",
        "usage_updated",
        "agent_activity",
        "usage_updated",
        "attempt_ended",
        "task_run_ended",
    ]
    assert [e.seq for e in live] == list(range(len(live)))
    assert len({e.task_run_id for e in live}) == 1
    assert replayed == live[6:]


def test_a_cursor_before_the_first_event_is_refused(rig_for: RigFor) -> None:
    rig = rig_for([(FAKE_SETUP, "happy")])

    async def scenario() -> None:
        task_run = rig.runner.start(rig.request())
        with pytest.raises(ValueError, match="after must be"):
            _ = [event async for event in task_run.events(after=-2)]
        _ = await task_run.result()

    run(scenario)


def test_status_and_records_show_the_end(rig_for: RigFor) -> None:
    rig = rig_for([(FAKE_SETUP, "happy")])

    async def scenario() -> None:
        task_run = rig.runner.start(rig.request())
        _ = await task_run.result()
        assert task_run.status == Ended(outcome=Outcome.DONE)
        record = await rig.records.get_task_run(task_run.id)
        assert record is not None
        assert record.outcome is Outcome.DONE
        assert [a.status for a in record.attempts] == [AttemptStatus.DONE]
        assert len(rig.records.transcripts[record.attempts[0].transcript_id]) == 5

    run(scenario)


def test_the_agent_setups_on_offer_are_listed(rig_for: RigFor) -> None:
    rig = rig_for([(FAKE_SETUP, "happy")])

    setups = run(rig.runner.list_agent_setups)

    assert [s.agent_setup for s in setups] == [FAKE_SETUP]
