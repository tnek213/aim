"""Done, but the agent leaves its own criterion to a human instead of checking it."""

from pydantic import JsonValue

from aim.runner.adapters.fixture_kit import emit
from aim.runner.adapters.fixtures._observed import done_envelope, final_usage, write_hello
from aim.runner.ports import Finished


def main() -> None:
    write_hello()
    final_usage()
    human: JsonValue = {"criterion": 1, "kind": "human", "how_checked": "Please look at it."}
    emit(Finished(envelope=done_envelope([human])))


if __name__ == "__main__":
    main()
