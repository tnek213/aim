"""Done, with evidence for criterion 1 and for a criterion 2 the Brief does not have."""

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
    extra: JsonValue = {"criterion": 2, "kind": "inspection", "how_checked": "Looked at it."}
    emit(Finished(envelope=done_envelope([COMMAND_EVIDENCE, extra])))


if __name__ == "__main__":
    main()
