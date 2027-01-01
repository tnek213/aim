"""The agent writes hello.txt, checks it and reports done with evidence."""

from aim.runner.adapters.fixture_kit import emit
from aim.runner.adapters.fixtures._observed import (
    COMMAND_EVIDENCE,
    FINAL_MESSAGE,
    done_envelope,
    final_usage,
    write_hello,
)
from aim.runner.ports import Finished


def main() -> None:
    write_hello()
    final_usage()
    emit(Finished(envelope=done_envelope([COMMAND_EVIDENCE]), final_message=FINAL_MESSAGE))


if __name__ == "__main__":
    main()
