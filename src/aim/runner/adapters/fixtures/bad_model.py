"""A model that does not exist, as in observed/bad-model.observed.jsonl. Claude Code reports it
as a result with subtype success but is_error true and exits with 1. Telling that apart is the
real adapter's job, so the fixture says it plainly."""

import sys

from aim.runner.adapters.fixture_kit import emit
from aim.runner.ports import CouldNotStart


def main() -> None:
    emit(CouldNotStart(reason="the model does not exist or the account has no access to it (404)"))
    sys.exit(1)


if __name__ == "__main__":
    main()
