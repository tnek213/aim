import hashlib
import os
import shutil
import tempfile
from pathlib import Path, PurePosixPath

from aim.runner import EnvironmentRef, PathNotBuilt


def _fingerprints(folder: Path) -> dict[PurePosixPath, str]:
    return {
        PurePosixPath(file.relative_to(folder).as_posix()): hashlib.sha256(
            file.read_bytes()
        ).hexdigest()
        for file in folder.rglob("*")
        if file.is_file()
    }


class TempFolderEnvironments:
    """Environments as temporary folders on the local host. It remembers each folder's files
    when it made it, to list what changed."""

    def __init__(self) -> None:
        self._made: dict[Path, dict[PurePosixPath, str]] = {}

    def make(self, from_folder: Path | None = None) -> EnvironmentRef:
        """The first environment, a copy of `from_folder` or empty. The Executor's job later
        (ADR 0007), done by the front ends for now."""
        path = Path(tempfile.mkdtemp(prefix="aim-environment-"))
        try:
            if from_folder is not None:
                source = from_folder.resolve(strict=True)
                if path.resolve().is_relative_to(source):
                    raise ValueError(f"{from_folder} holds the environments themselves")
                # Links are copied as links, so nothing outside the starting point is copied.
                _ = shutil.copytree(source, path, symlinks=True, dirs_exist_ok=True)
                # copytree gives the folder the source's mode. Keep it private.
                os.chmod(path, 0o700)
        except BaseException:
            shutil.rmtree(path, ignore_errors=True)
            raise
        self._made[path] = _fingerprints(path)
        return EnvironmentRef(path=path)

    async def changed_files(self, environment: EnvironmentRef) -> list[PurePosixPath]:
        before = self._made[environment.path]
        now = _fingerprints(environment.path)
        return sorted(
            name for name in before.keys() | now.keys() if before.get(name) != now.get(name)
        )

    async def fresh(self, environment: EnvironmentRef) -> EnvironmentRef:
        del environment
        # TODO(skeleton): a new copy of the starting point, for an agent that starts over
        # (ADR 0009).
        raise PathNotBuilt(None, "ADR 0009", "a fresh Environment for an agent that starts over")

    async def remove(self, environment: EnvironmentRef) -> None:
        """Removes an environment this adapter made, and refuses any other folder."""
        if environment.path not in self._made:
            raise ValueError(f"{environment.path} is not an environment made here")
        shutil.rmtree(environment.path, ignore_errors=True)
        del self._made[environment.path]
