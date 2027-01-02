"""scripts/private-parts.py finds every way to reach a private part, and takes only named
exceptions in tests/private/ (ADR 0019)."""

import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / "scripts" / "private-parts.py"

PYPROJECT = '[project]\nname = "x"\n'
RUNNER = {
    "src/demo/__init__.py": "",
    "src/demo/runner/__init__.py": "from demo.runner._run import run\n",
    "src/demo/runner/_run.py": "from demo.runner._envelope import schema\n\n\ndef run() -> None: ...\n",
    "src/demo/runner/_envelope.py": "def schema() -> None: ...\n",
}


def problems(tmp_path: Path, files: dict[str, str], pyproject: str = PYPROJECT) -> str:
    """What the script reports for a repository of these files, empty when it passes."""
    for name, text in {**RUNNER, **files, "pyproject.toml": pyproject}.items():
        path = tmp_path / name
        path.parent.mkdir(parents=True, exist_ok=True)
        _ = path.write_text(text)
    done = subprocess.run(
        [sys.executable, str(SCRIPT), "--root", str(tmp_path), "--package", "demo"],
        capture_output=True,
        text=True,
        check=False,
    )
    assert (done.returncode == 0) == (not done.stderr), done.stderr
    return done.stderr


def test_a_package_may_use_its_own_private_parts(tmp_path: Path) -> None:
    assert problems(tmp_path, {"tests/test_ok.py": "from demo.runner import run\n"}) == ""


@pytest.mark.parametrize(
    "code",
    [
        "from demo.runner._envelope import schema\n",
        "from demo.runner import _run\n",
        "import demo.runner._run\n",
        "import demo.runner._run as run\n",
        "from typing import TYPE_CHECKING\nif TYPE_CHECKING:\n    from demo.runner._run import run\n",
        'TARGET = "demo.runner._run.run"\n',
        "class A:\n    _x = 1\n\n\nprint(A()._x)\n",
        "from demo.runner._envelope import schema  # noqa: PLC2701\n",
        '# /// script\n# [tool.ruff.lint]\n# ignore = ["SLF001"]\n# ///\nprint(object()._x)\n',
    ],
)
def test_a_test_cannot_reach_a_private_part(tmp_path: Path, code: str) -> None:
    assert problems(tmp_path, {"tests/test_bad.py": code}) != ""


def test_another_package_cannot_reach_a_private_part(tmp_path: Path) -> None:
    found = problems(tmp_path, {"src/demo/cli/__init__.py": "from ..runner._run import run\n"})

    assert "demo.runner._run" in found


def test_a_named_test_in_tests_private_may(tmp_path: Path) -> None:
    pyproject = (
        f'{PYPROJECT}[tool.aim.private-tests]\n"tests/private/test_envelope.py" = "hard, #1"\n'
    )
    code = "from demo.runner._envelope import schema\n"

    assert problems(tmp_path, {"tests/private/test_envelope.py": code}, pyproject) == ""


@pytest.mark.parametrize(
    ("name", "path"),
    [
        ("tests/private/test_unnamed.py", "tests/private/test_envelope.py"),
        ("tests/private/../test_bad.py", "tests/test_bad.py"),
        ("tests/private/*.py", "tests/private/test_envelope.py"),
        ("tests/runner/test_bad.py", "tests/runner/test_bad.py"),
    ],
)
def test_an_exception_names_one_existing_file_in_tests_private(
    tmp_path: Path, name: str, path: str
) -> None:
    pyproject = f'{PYPROJECT}[tool.aim.private-tests]\n"{name}" = "hard, #1"\n'
    code = "from demo.runner._envelope import schema\n"

    assert problems(tmp_path, {path: code}, pyproject) != ""


def test_an_exception_gives_a_reason(tmp_path: Path) -> None:
    pyproject = f'{PYPROJECT}[tool.aim.private-tests]\n"tests/private/test_envelope.py" = " "\n'

    found = problems(tmp_path, {"tests/private/test_envelope.py": ""}, pyproject)

    assert "reason" in found
