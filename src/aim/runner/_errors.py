from aim.runner._result import AttemptStatus, Outcome


class InvalidTaskRunRequest(ValueError):
    """A request the runner refuses before it starts anything."""


class PathNotBuilt(NotImplementedError):
    """A runner path the walking skeleton leaves out on purpose. It names what the path will
    return once built and the ADR that decides it."""

    def __init__(self, will_return: Outcome | AttemptStatus | None, adr: str, what: str) -> None:
        self.will_return: Outcome | AttemptStatus | None = will_return
        self.adr: str = adr
        match will_return:
            case Outcome():
                returns = f"outcome {will_return.value}, "
            case AttemptStatus():
                returns = f"attempt status {will_return.value}, "
            case None:
                returns = ""
        super().__init__(f"not built yet: {what} ({returns}{adr})")
