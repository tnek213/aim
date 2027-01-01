"""Done for criterion 1, and criterion 2, marked for a human, prepared for a human to try."""

from pydantic import JsonValue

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
    human: JsonValue = {
        "criterion": 2,
        "kind": "human",
        "command": None,
        "how_checked": "Prepared hello.txt. Open it and judge whether the greeting feels friendly.",
    }
    emit(Finished(envelope=done_envelope([COMMAND_EVIDENCE, human])))


if __name__ == "__main__":
    main()
