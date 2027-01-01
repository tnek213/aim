"""The `aim` command, wired to the fake adapters."""

import pytest

from aim.cli import EXIT_DONE, EXIT_ERRORED, main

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


def test_an_error_in_the_runner_exits_as_errored(capsys: pytest.CaptureFixture[str]) -> None:
    # Awaiting verification is a path not built yet, so the runner errors. Once it is built,
    # this run ends with another outcome and exits with 1 instead.
    code = main(["run", *GOAL, "--criterion", "a", "--human-criterion", "b"])

    assert code == EXIT_ERRORED
    assert "not built yet" in capsys.readouterr().err


def test_setups_lists_the_agent_setups(capsys: pytest.CaptureFixture[str]) -> None:
    code = main(["setups"])

    assert code == EXIT_DONE
    assert capsys.readouterr().out == "fake local fake-model (low)\n"
