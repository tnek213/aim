"""The `aim` command, wired to the fake adapters."""

import pytest

from aim.cli import EXIT_DONE, EXIT_ERRORED, EXIT_OTHER_OUTCOME, main

GOAL = ["--goal", 'Create hello.txt containing exactly "hi"']


def test_run_prints_progress_and_the_result(capsys: pytest.CaptureFixture[str]) -> None:
    code = main(["run", *GOAL, "--criterion", "hello.txt contains exactly hi"])

    out = capsys.readouterr().out
    assert code == EXIT_DONE
    assert "attempt 1: fake local fake-model (low)" in out
    assert "outcome: done" in out
    assert "criterion 1: hello.txt contains exactly hi" in out


def test_an_empty_goal_is_refused(capsys: pytest.CaptureFixture[str]) -> None:
    code = main(["run", "--goal", " ", "--criterion", "anything"])

    assert code == EXIT_ERRORED
    assert "the goal is empty" in capsys.readouterr().err


def test_a_human_criterion_ends_awaiting_verification(
    capsys: pytest.CaptureFixture[str],
) -> None:
    code = main(["run", *GOAL, "--criterion", "a", "--human-criterion", "b"])

    assert code == EXIT_OTHER_OUTCOME
    assert "outcome: awaiting_verification" in capsys.readouterr().out


def test_setups_lists_the_agent_setups(capsys: pytest.CaptureFixture[str]) -> None:
    code = main(["setups"])

    assert code == EXIT_DONE
    assert capsys.readouterr().out == "fake local fake-model (low)\n"
