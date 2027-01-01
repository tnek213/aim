from pathlib import Path

from aim.runner._model import Model


class EnvironmentRef(Model):
    """Where an agent works: a folder on the local host for now (ADR 0003)."""

    path: Path
