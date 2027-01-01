"""The import rules in pyproject.toml. The import-linter contracts must name every private module
of the runner, since import-linter's wildcards cannot match a name prefix such as `_`. And only a
test in tests/private/ may reach a private part (ADR 0019)."""

import tomllib
from pathlib import Path

from pydantic import BaseModel, Field

ROOT = Path(__file__).resolve().parent.parent


class _Contract(BaseModel):
    name: str
    source_modules: list[str] = []
    forbidden_modules: list[str] = []


class _ImportLinter(BaseModel):
    contracts: list[_Contract]


class _Tool(BaseModel):
    importlinter: _ImportLinter


class _Pyproject(BaseModel):
    tool: _Tool


def test_every_private_runner_module_is_in_the_contracts() -> None:
    private = {
        f"aim.runner.{file.stem}"
        for file in (ROOT / "src" / "aim" / "runner").glob("_*.py")
        if file.stem != "__init__"
    }
    pyproject = _Pyproject.model_validate(tomllib.loads((ROOT / "pyproject.toml").read_text()))
    modules = {
        c.name: {*c.source_modules, *c.forbidden_modules}
        for c in pyproject.tool.importlinter.contracts
    }

    assert private <= modules["The runner never imports its adapters or the front ends"]
    assert private <= modules["The front ends use only the runner's interface and adapters"]


class _PerFileIgnores(BaseModel):
    per_file_ignores: dict[str, list[str]] = Field(default={}, alias="per-file-ignores")
    ignore: list[str] = []
    extend_ignore: list[str] = Field(default=[], alias="extend-ignore")


class _Ruff(BaseModel):
    lint: _PerFileIgnores


class _RuffTool(BaseModel):
    ruff: _Ruff


class _RuffPyproject(BaseModel):
    tool: _RuffTool


PRIVATE_RULES = {"PLC2701", "SLF001"}


def test_only_a_test_in_tests_private_may_reach_a_private_part() -> None:
    pyproject = _RuffPyproject.model_validate(tomllib.loads((ROOT / "pyproject.toml").read_text()))
    lint = pyproject.tool.ruff.lint
    assert not PRIVATE_RULES & {rule.upper() for rule in [*lint.ignore, *lint.extend_ignore]}
    excepted = [
        path
        for path, rules in lint.per_file_ignores.items()
        if PRIVATE_RULES & {rule.upper() for rule in rules}
    ]
    for path in excepted:
        # One named file at a time, so an exception never covers a whole folder.
        assert path.startswith("tests/private/"), path
        assert path.endswith(".py"), path
        assert not any(c in path for c in "*?[]"), path
        assert (ROOT / path).is_file(), path
