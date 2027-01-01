"""The agent cannot reach the goal and says so."""

from aim.runner.adapters.fixture_kit import emit
from aim.runner.adapters.fixtures._observed import HANDOVER, final_usage, write_hello
from aim.runner.ports import Finished


def main() -> None:
    write_hello()
    final_usage()
    emit(
        Finished(
            envelope={
                "outcome": "gave_up",
                "question": None,
                "handover": HANDOVER,
                "answer": None,
                "evidence": [],
                "assumptions": [],
            }
        )
    )


if __name__ == "__main__":
    main()
