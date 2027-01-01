"""The agent says done but leaves its criterion without evidence, which fails the Attempt."""

from aim.runner.adapters.fixture_kit import emit
from aim.runner.adapters.fixtures._observed import done_envelope, final_usage, write_hello
from aim.runner.ports import Finished


def main() -> None:
    write_hello()
    final_usage()
    emit(Finished(envelope=done_envelope([])))


if __name__ == "__main__":
    main()
