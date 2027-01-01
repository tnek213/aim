import hashlib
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
        if from_folder is not None:
            _ = shutil.copytree(from_folder, path, dirs_exist_ok=True)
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
        shutil.rmtree(environment.path, ignore_errors=True)
        _ = self._made.pop(environment.path, None)
