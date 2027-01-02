"""A Task run that needs a human: needs input ends it at once (ADR 0021), and criteria marked
for a human await verification (ADR 0016)."""

from pathlib import PurePosixPath

from rig import OTHER_SETUP, Rig, RigFor, run

from aim.runner import (
    AgentSetup,
    AttemptStatus,
    AwaitingVerification,
    EvidenceKind,
    NeedsInput,
    Summary,
    TaskRunResult,
)
from aim.runner.adapters.process_harness import FAKE_SETUP


def result_of(
    rig: Rig, *setups: AgentSetup, human_criterion: str | None = None
) -> TaskRunResult[Summary]:
    async def scenario() -> TaskRunResult[Summary]:
        request = rig.request(*setups, human_criterion=human_criterion)
        return await rig.runner.start(request).result()

    return run(scenario)


def test_an_agent_that_needs_input_asks_with_a_handover(rig_for: RigFor) -> None:
    rig = rig_for([(FAKE_SETUP, "needs_input")])

    result = result_of(rig)

    assert isinstance(result, NeedsInput)
    assert result.question == "Should hello.txt end with a newline?"
    assert result.handover is not None
    assert result.handover.changed_files == [PurePosixPath("hello.txt")]
    assert [a.status for a in result.attempts] == [AttemptStatus.NEEDS_INPUT]


def test_needs_input_skips_the_later_setups(rig_for: RigFor) -> None:
    rig = rig_for([(FAKE_SETUP, "needs_input"), (OTHER_SETUP, "happy")])

    result = result_of(rig, FAKE_SETUP, OTHER_SETUP)

    assert isinstance(result, NeedsInput)
    assert [a.agent_setup for a in result.attempts] == [FAKE_SETUP]


def test_criteria_for_a_human_await_verification(rig_for: RigFor) -> None:
    rig = rig_for([(FAKE_SETUP, "human_criterion")])

    result = result_of(rig, human_criterion="The greeting feels friendly")

    assert isinstance(result, AwaitingVerification)
    assert result.answer.summary
    assert [e.kind for e in result.evidence] == [EvidenceKind.COMMAND, EvidenceKind.HUMAN]
    assert result.assumptions == []
    assert [a.status for a in result.attempts] == [AttemptStatus.DONE]
