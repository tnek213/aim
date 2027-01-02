"""An Attempt after the first is told how to go on from the earlier work: to weigh its
Handover, not follow it, and to inspect the Environment (ADR 0009)."""

from rig import CRITERION, OTHER_SETUP, RigFor, run

from aim.runner import AgentActivity, AgentSetup
from aim.runner.adapters.process_harness import FAKE_SETUP

GOAL = 'Create hello.txt containing exactly "hi"'


def instructions_read(rig_for: RigFor, *scripts: tuple[AgentSetup, str]) -> str:
    """The instructions the echo_instructions agent reported reading."""
    rig = rig_for(scripts)

    async def scenario() -> list[str]:
        task_run = rig.runner.start(rig.request(*(setup for setup, _ in scripts)))
        return [
            e.text
            async for e in task_run.events()
            if isinstance(e, AgentActivity) and e.kind == "message"
        ]

    [read] = run(scenario)
    return read


def test_the_first_attempt_gets_no_part_on_going_on(rig_for: RigFor) -> None:
    read = instructions_read(rig_for, (FAKE_SETUP, "echo_instructions"))

    assert GOAL in read
    assert CRITERION in read
    assert "earlier attempt" not in read.lower()
    assert "weigh" not in read.lower()


def test_an_attempt_after_a_handover_is_told_to_weigh_it(rig_for: RigFor) -> None:
    read = instructions_read(rig_for, (FAKE_SETUP, "gave_up"), (OTHER_SETUP, "echo_instructions"))

    assert GOAL in read
    assert CRITERION in read
    assert "Wrote hello.txt with printf and checked its bytes with od." in read
    assert "Check the file again and report done." in read
    assert "- hello.txt" in read
    assert "weigh it rather than follow it" in read.lower()
    assert "inspect" in read.lower()


def test_an_attempt_after_no_handover_is_told_there_is_none(rig_for: RigFor) -> None:
    read = instructions_read(rig_for, (FAKE_SETUP, "crash"), (OTHER_SETUP, "echo_instructions"))

    assert GOAL in read
    assert CRITERION in read
    assert "left no handover" in read
    assert "inspect" in read.lower()


def test_a_setup_that_could_not_start_is_no_earlier_attempt(rig_for: RigFor) -> None:
    read = instructions_read(rig_for, (FAKE_SETUP, "bad_model"), (OTHER_SETUP, "echo_instructions"))

    assert GOAL in read
    assert "earlier attempt" not in read.lower()


def test_a_setup_that_could_not_start_keeps_the_handover_before_it(rig_for: RigFor) -> None:
    third = AgentSetup(harness="fake", account_id="local", model="third-model", effort=None)

    read = instructions_read(
        rig_for,
        (FAKE_SETUP, "gave_up"),
        (OTHER_SETUP, "bad_model"),
        (third, "echo_instructions"),
    )

    assert "Check the file again and report done." in read
