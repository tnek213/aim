"""An agent that starts and then keeps working, for cancelling."""

import time

from aim.runner.adapters.fixture_kit import emit
from aim.runner.ports import Activity


def main() -> None:
    emit(Activity(kind="message", text="Thinking about hello.txt."))
    time.sleep(30)


if __name__ == "__main__":
    main()
