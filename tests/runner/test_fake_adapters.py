"""The fake Environments keep to their own folders, so tests and front ends cannot harm others."""

import asyncio
import stat
from pathlib import Path

import pytest

from aim.runner import EnvironmentRef
from aim.runner.adapters.temp_folder_environments import TempFolderEnvironments


def test_only_environments_made_here_are_removed(tmp_path: Path) -> None:
    keep = tmp_path / "project"
    keep.mkdir()

    with pytest.raises(ValueError, match="not an environment made here"):
        asyncio.run(TempFolderEnvironments().remove(EnvironmentRef(path=keep)))

    assert keep.is_dir()


def test_a_copy_keeps_links_as_links_and_stays_private(tmp_path: Path) -> None:
    secret = tmp_path / "secret.txt"
    _ = secret.write_text("outside the starting point")
    start = tmp_path / "start"
    start.mkdir()
    start.chmod(0o755)
    (start / "link").symlink_to(secret)
    environments = TempFolderEnvironments()

    environment = environments.make(start)

    copied = environment.path / "link"
    assert copied.is_symlink()
    assert stat.S_IMODE(environment.path.stat().st_mode) == 0o700
    asyncio.run(environments.remove(environment))


def test_a_starting_point_that_holds_the_environments_is_refused(tmp_path: Path) -> None:
    environments = TempFolderEnvironments()
    probe = environments.make()
    parent = probe.path.parent
    before = set(parent.iterdir())

    with pytest.raises(ValueError, match="holds the environments"):
        _ = environments.make(parent)

    assert set(parent.iterdir()) == before
    asyncio.run(environments.remove(probe))
    del tmp_path
