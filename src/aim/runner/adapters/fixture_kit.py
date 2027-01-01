"""What fixture scripts use to talk like a harness (ADR 0018)."""

import sys

from aim.runner.ports import (
    Activity,
    CouldNotStart,
    Crashed,
    Finished,
    QuotaObserved,
    UsageReported,
)


def emit(
    line: Activity | UsageReported | QuotaObserved | Finished | CouldNotStart | Crashed,
) -> None:
    """Prints one harness line as JSON, at once, as a harness streams its output."""
    _ = sys.stdout.write(line.model_dump_json() + "\n")
    _ = sys.stdout.flush()
