"""Done with evidence, but an answer that does not match the caller's model."""

from aim.runner.adapters.fixture_kit import emit
from aim.runner.adapters.fixtures._observed import COMMAND_EVIDENCE, final_usage, write_hello
from aim.runner.ports import Finished


def main() -> None:
    write_hello()
    final_usage()
    emit(
        Finished(
            envelope={
                "outcome": "done",
                "answer": {"title": "hello.txt"},
                "evidence": [COMMAND_EVIDENCE],
            }
        )
    )


if __name__ == "__main__":
    main()
