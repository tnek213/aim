from collections.abc import Iterator, Sequence

import pytest
from rig import Rig, RigFor, make_rig

from aim.runner import AgentSetup


@pytest.fixture
def rig_for() -> Iterator[RigFor]:
    """Builds Rigs, and removes their Environments afterwards."""
    made: list[Rig] = []

    def make(scripts: Sequence[tuple[AgentSetup, str]]) -> Rig:
        rig = make_rig(scripts)
        made.append(rig)
        return rig

    yield make
    for rig in made:
        rig.remove_environment()
