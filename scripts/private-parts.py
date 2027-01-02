"""Checks that no code reaches a private part of AIM from outside it (ADR 0019).

    private-parts [--root DIR] [--package NAME]

A private part is a module or name that starts with one underscore, such as aim.runner._run or
_over. Code inside a package may use the package's own private parts: src/aim/runner/_run.py may
import aim.runner._envelope. Any other file may not, tests and scripts included. It checks

- every import, also one used only in annotations,
- every string that names a private part, such as a monkeypatch target, but not a docstring,
- every use of a private member outside its class, with Ruff's SLF001.

Ruff runs with --isolated and --ignore-noqa, so no setting, inline script block or noqa comment
can switch the check off. The only exceptions are test files in tests/private/, each named in
[tool.aim.private-tests] of pyproject.toml with the reason and the pull request where the user
approved it. A file there that is not named, or a name that is not such a file, fails the check.
"""

import argparse
import ast
import re
import subprocess
import sys
import tomllib
from pathlib import Path, PurePosixPath

from pydantic import BaseModel, Field, ValidationError

ROOT = Path(__file__).resolve().parent.parent
PACKAGE = "aim"
SOURCE = PurePosixPath("src")
EXCEPTIONS = PurePosixPath("tests/private")
SKIPPED = {"__pycache__", "node_modules", "site", "typings"}


class _Args(BaseModel):
    root: Path
    package: str


class _Aim(BaseModel):
    private_tests: dict[str, str] = Field(default={}, alias="private-tests")


class _Tool(BaseModel):
    aim: _Aim = _Aim()


class _Pyproject(BaseModel):
    tool: _Tool = _Tool()


def is_private(part: str) -> bool:
    return part.startswith("_") and not part.startswith("__")


def module_of(path: PurePosixPath) -> str | None:
    """The module a file under src/ defines, None for any other file."""
    if path.parts[: len(SOURCE.parts)] != SOURCE.parts:
        return None
    parts = list(path.relative_to(SOURCE).with_suffix("").parts)
    if parts[-1] == "__init__":
        _ = parts.pop()
    return ".".join(parts)


def owner(name: str) -> str | None:
    """The package that owns the first private part of a dotted name, None if it has none."""
    parts = name.split(".")
    for index, part in enumerate(parts):
        if is_private(part):
            return ".".join(parts[:index])
    return None


def may_reach(importer: str | None, name: str) -> bool:
    """Whether a file defining the module importer may use the dotted name."""
    package = owner(name)
    if package is None:
        return True
    if importer is None:
        return False
    return importer == package or importer.startswith(f"{package}.")


def absolute(importer: str | None, package_file: bool, level: int, module: str | None) -> str:
    """The module a relative import names. Outside src/ it cannot name part of AIM."""
    if importer is None:
        return ""
    parts = importer.split(".")
    base = parts if package_file else parts[:-1]
    base = base[: len(base) - (level - 1)] if level > 1 else base
    return ".".join([*base, *([module] if module is not None else [])])


def private_names(package: str) -> re.Pattern[str]:
    """A dotted name inside the package with a private part, such as aim.runner._run.schema."""
    return re.compile(rf"\b{re.escape(package)}(?:\.\w+)*\._[A-Za-z0-9]\w*")


def reached(
    tree: ast.Module, importer: str | None, package_file: bool, package: str
) -> list[tuple[int, str]]:
    """The private parts of AIM a file reaches from outside them, with their lines."""
    found: list[tuple[int, str]] = []
    # A docstring may name a private part: it only describes it.
    docstrings = {
        id(node.body[0].value)
        for node in ast.walk(tree)
        if isinstance(node, (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef))
        and node.body
        and isinstance(node.body[0], ast.Expr)
        and isinstance(node.body[0].value, ast.Constant)
    }
    for node in ast.walk(tree):
        if id(node) in docstrings or not isinstance(node, ast.stmt | ast.expr):
            continue
        names: list[str] = []
        match node:
            case ast.Import():
                names = [alias.name for alias in node.names]
            case ast.ImportFrom(module=module, level=level):
                base = (
                    module or "" if level == 0 else absolute(importer, package_file, level, module)
                )
                names = [base, *(f"{base}.{alias.name}" for alias in node.names)]
            case ast.Constant(value=str(text)):
                names = [m.group(0) for m in private_names(package).finditer(text)]
            case _:
                pass
        found += [
            (node.lineno, name)
            for name in names
            if name.split(".")[0] == package and not may_reach(importer, name)
        ]
    return found


def python_files(root: Path) -> list[PurePosixPath]:
    """Every Python file of the repository, outside hidden folders, built sites, tools and
    third-party stubs."""
    return sorted(
        PurePosixPath(path.relative_to(root).as_posix())
        for path in root.rglob("*.py")
        if path.is_file()
        and not any(
            part.startswith(".") or part in SKIPPED for part in path.relative_to(root).parts[:-1]
        )
    )


def exceptions(root: Path, files: list[PurePosixPath]) -> tuple[set[PurePosixPath], list[str]]:
    """The test files excepted, and the problems with the list of them."""
    problems: list[str] = []
    try:
        pyproject = _Pyproject.model_validate(tomllib.loads((root / "pyproject.toml").read_text()))
    except (OSError, tomllib.TOMLDecodeError, ValidationError) as error:
        return set(), [f"pyproject.toml: cannot read [tool.aim.private-tests]: {error}"]
    named: set[PurePosixPath] = set()
    for name, reason in pyproject.tool.aim.private_tests.items():
        path = PurePosixPath(name)
        canonical = (
            str(path) == name
            and path.parent == EXCEPTIONS
            and path.name.startswith("test_")
            and path.suffix == ".py"
        )
        if not canonical:
            problems.append(f"{name}: an exception must name a test file directly in {EXCEPTIONS}/")
        elif path not in files:
            problems.append(f"{name}: there is no such file")
        elif not reason.strip():
            problems.append(f"{name}: give the reason and the pull request that approved it")
        else:
            named.add(path)
    for path in files:
        if path.parts[: len(EXCEPTIONS.parts)] == EXCEPTIONS.parts and path not in named:
            problems.append(f"{path}: not named in [tool.aim.private-tests] of pyproject.toml")
    return named, problems


def check(root: Path, package: str) -> list[str]:
    files = python_files(root)
    excepted, problems = exceptions(root, files)
    checked = [path for path in files if path not in excepted]
    for path in checked:
        try:
            tree = ast.parse((root / path).read_text(), str(path))
        except SyntaxError as error:
            problems.append(f"{path}: {error}")
            continue
        problems += [
            f"{path}:{line}: reaches the private part {name} (ADR 0019)"
            for line, name in reached(tree, module_of(path), path.name == "__init__.py", package)
        ]
    if checked:
        ruff = subprocess.run(
            [
                "ruff",
                "check",
                "--isolated",
                "--ignore-noqa",
                "--select",
                "SLF001",
                "--output-format",
                "concise",
                "--quiet",
                *map(str, checked),
            ],
            cwd=root,
            capture_output=True,
            text=True,
            check=False,
        )
        problems += [line for line in ruff.stdout.splitlines() if line.strip()]
        if ruff.returncode not in (0, 1):
            problems.append(f"ruff failed: {ruff.stderr.strip()}")
    return problems


def main() -> int:
    parser = argparse.ArgumentParser(description="Checks that no code reaches a private part.")
    _ = parser.add_argument("--root", type=Path, default=ROOT, help="the repository to check")
    _ = parser.add_argument("--package", default=PACKAGE, help="the package under src/")
    args = _Args.model_validate(vars(parser.parse_args()))
    problems = check(args.root, args.package)
    for problem in problems:
        print(problem, file=sys.stderr)
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
