"""The agent reports back with an envelope that does not match its schema."""

from aim.runner.adapters.fixture_kit import emit
from aim.runner.adapters.fixtures._observed import final_usage, write_hello
from aim.runner.ports import Finished


def main() -> None:
    write_hello()
    final_usage()
    emit(Finished(envelope={"outcome": "done", "evidence": "I checked it."}))


if __name__ == "__main__":
    main()
