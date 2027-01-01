"""The import-linter contracts in pyproject.toml must name every private module of the runner,
since import-linter's wildcards cannot match a name prefix such as `_`."""

import tomllib
from pathlib import Path

from pydantic import BaseModel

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
