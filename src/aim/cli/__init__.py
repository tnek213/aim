"""The `aim` command: runs a Task run and prints its progress and result (ADR 0011)."""

from aim.cli._main import EXIT_DONE, EXIT_ERRORED, EXIT_OTHER_OUTCOME, main, run

__all__ = ["EXIT_DONE", "EXIT_ERRORED", "EXIT_OTHER_OUTCOME", "main", "run"]
