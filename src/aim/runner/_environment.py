from pathlib import Path

from aim.runner._model import Model


# TODO(later): a Sandbox and a Host beyond the local one, with the Workspace beside AIM's own
# folder (ADR 0024).
class EnvironmentRef(Model):
    """Where an agent works: a folder on the local host for now (ADR 0003)."""

    path: Path
