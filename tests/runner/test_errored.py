"""An exception inside the runner is not an outcome (ADR 0014)."""

import pytest
from rig import RigFor, run

from aim.runner import AttemptStatus, Errored, PathNotBuilt, TaskRunEvent
from aim.runner.adapters.process_harness import FAKE_SETUP


def test_an_error_shows_in_status_result_and_events(rig_for: RigFor) -> None:
    # A crash falls through once that is built. Until then it is a path not built.
    rig = rig_for([(FAKE_SETUP, "crash")])

    async def scenario() -> None:
        task_run = rig.runner.start(rig.request())
        with pytest.raises(PathNotBuilt):
            _ = await task_run.result()
        assert isinstance(task_run.status, Errored)
        assert "crashed Attempt" in task_run.status.message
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
