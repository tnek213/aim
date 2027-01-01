"""What makes a request invalid before anything starts."""

import pytest
from pydantic import ValidationError
from rig import Rig, RigFor, run

from aim.runner import Brief, Criterion, InvalidTaskRunRequest
from aim.runner.adapters.process_harness import FAKE_SETUP


def test_a_brief_needs_a_goal() -> None:
    with pytest.raises(ValidationError, match="goal is empty"):
        _ = Brief(goal="  ", acceptance_criteria=[Criterion(text="something")])


def test_a_brief_needs_a_criterion() -> None:
    with pytest.raises(ValidationError, match="at least 1"):
        _ = Brief(goal="Do it", acceptance_criteria=[])


def test_a_task_run_needs_an_agent_setup(rig_for: RigFor) -> None:
    rig: Rig = rig_for([(FAKE_SETUP, "happy")])

    async def scenario() -> None:
        with pytest.raises(InvalidTaskRunRequest):
            _ = rig.runner.start(rig.request(planned=[]))

    run(scenario)
