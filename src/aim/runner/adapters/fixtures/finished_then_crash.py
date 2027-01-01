"""The happy run's report, then an exit with an error code: not done after all."""

import sys

from aim.runner.adapters.fixture_kit import emit
from aim.runner.adapters.fixtures._observed import (
    COMMAND_EVIDENCE,
    done_envelope,
    final_usage,
    write_hello,
)
from aim.runner.ports import Finished


def main() -> None:
    write_hello()
    final_usage()
    emit(Finished(envelope=done_envelope([COMMAND_EVIDENCE])))
    _ = sys.stderr.write("Error: the process died while shutting down\n")
    sys.exit(1)


if __name__ == "__main__":
    main()
