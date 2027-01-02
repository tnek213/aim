"""The agent reports the instructions it read on stdin as a message, then runs as happy does."""

import sys

from aim.runner.adapters.fixture_kit import emit
from aim.runner.adapters.fixtures import happy
from aim.runner.ports import Activity


def main() -> None:
    emit(Activity(kind="message", text=sys.stdin.read()))
    happy.main()


if __name__ == "__main__":
    main()
