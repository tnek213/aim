"""An exception inside the runner is not an outcome (ADR 0014)."""

import asyncio
from typing import override

import pytest
from rig import RigFor, run

from aim.runner import AgentRunner, AttemptStatus, Errored, PathNotBuilt, TaskRunEvent, TaskRunId
from aim.runner.adapters.memory_records import InMemoryRecordStore
from aim.runner.adapters.process_harness import FAKE_SETUP, ProcessHarness, fixture


def test_an_error_shows_in_status_result_and_events(rig_for: RigFor) -> None:
    # Starting over is a path not built yet, so the runner errors. Once it is built, pick
    # another path not built.
    rig = rig_for([(FAKE_SETUP, "start_over")])

    async def scenario() -> None:
        task_run = rig.runner.start(rig.request())
        with pytest.raises(PathNotBuilt):
            _ = await task_run.result()
        assert isinstance(task_run.status, Errored)
        assert "starts over" in task_run.status.message
        seen: list[TaskRunEvent] = []
        with pytest.raises(PathNotBuilt):
            async for event in task_run.events():
                seen.append(event)
        assert [e.type for e in seen][-1] != "task_run_ended"
        record = await rig.records.get_task_run(task_run.id)
        assert record is not None
        assert record.outcome is None
        assert record.error == task_run.status.message
        assert [a.status for a in record.attempts] == [AttemptStatus.FAILED]

    run(scenario)


class _BrokenStore(InMemoryRecordStore):
    @override
    async def record_error(self, task_run_id: TaskRunId, message: str) -> None:
        del task_run_id, message
        raise OSError("the disk is full")


def test_the_task_run_ends_even_if_recording_the_error_fails(rig_for: RigFor) -> None:
    rig = rig_for([(FAKE_SETUP, "start_over")])
    runner = AgentRunner(
        harness=ProcessHarness([(FAKE_SETUP, fixture("start_over"))]),
        environments=rig.environments,
        records=_BrokenStore(),
        clock=rig.clock,
    )

    async def scenario() -> None:
        task_run = runner.start(rig.request())
        with pytest.raises(PathNotBuilt) as raised:
            _ = await asyncio.wait_for(task_run.result(), timeout=10)
        assert isinstance(task_run.status, Errored)
        assert any("the disk is full" in note for note in raised.value.__notes__)

    run(scenario)
