"""A fake harness that runs fixture scripts as processes, the way a real harness runs an agent
(ADR 0018)."""

import asyncio
import os
import sys
from collections.abc import AsyncIterator, Sequence
from pathlib import Path

from pydantic import JsonValue, TypeAdapter, ValidationError

from aim.runner import (
    AgentSetup,
    AvailableAgentSetup,
    EnvironmentRef,
    Estimate,
    PathNotBuilt,
    ResumeHandle,
    Usage,
)
from aim.runner.ports import (
    Activity,
    CouldNotStart,
    Crashed,
    Finished,
    HarnessEvent,
    HarnessExit,
    HarnessLine,
    QuotaObserved,
    UsageReported,
)

FIXTURES = Path(__file__).parent / "fixtures"

# The one Agent setup the front ends offer for now.
# TODO(skeleton): one harness with one static Agent setup, no loop over real harnesses.
FAKE_SETUP = AgentSetup(harness="fake", account_id="local", model="fake-model", effort="low")

_LINE: TypeAdapter[HarnessLine] = TypeAdapter(HarnessLine)
_STDERR_TAIL = 2000


def fixture(name: str) -> Path:
    """The path of a fixture script by its name, such as "happy"."""
    return FIXTURES / f"{name}.py"


class ProcessSession:
    """One fixture script at work. Its JSON lines are events, and the last may say how it ended."""

    def __init__(
        self, script: Path, environment: EnvironmentRef, instructions: str, session_id: str
    ) -> None:
        self._script: Path = script
        self._environment: EnvironmentRef = environment
        self._instructions: str = instructions
        self._session_id: str = session_id
        self._process: asyncio.subprocess.Process | None = None
        self._stderr: asyncio.Task[bytes] | None = None
        self._exit: HarnessExit | None = None
        self._unreadable: str | None = None

    async def _start(self) -> asyncio.subprocess.Process:
        process = await asyncio.create_subprocess_exec(
            sys.executable,
            str(self._script),
            cwd=self._environment.path,
            env={**os.environ, "AIM_SESSION_ID": self._session_id},
            stdin=asyncio.subprocess.PIPE,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
        )
        assert process.stdin is not None
        assert process.stderr is not None
        process.stdin.write(self._instructions.encode())
        process.stdin.close()
        self._stderr = asyncio.create_task(process.stderr.read())
        self._process = process
        return process

    async def events(self) -> AsyncIterator[HarnessEvent]:
        process = await self._start()
        assert process.stdout is not None
        async for raw in process.stdout:
            text = raw.decode().strip()
            if not text:
                continue
            try:
                line = _LINE.validate_json(text)
            except ValidationError:
                self._unreadable = text[:200]
                continue
            match line:
                case Activity() | UsageReported() | QuotaObserved():
                    yield line
                case Finished() | CouldNotStart() | Crashed():
                    self._exit = line

    async def wait(self) -> HarnessExit:
        assert self._process is not None
        assert self._stderr is not None
        exit_code = await self._process.wait()
        stderr = (await self._stderr).decode(errors="replace")[-_STDERR_TAIL:]
        if self._unreadable is not None:
            return Crashed(exit_code=exit_code, stderr_tail=f"unreadable line: {self._unreadable}")
        match self._exit:
            case CouldNotStart() | Crashed():
                return self._exit
            case Finished() if exit_code == 0:
                return self._exit
            case Finished() | None:
                # Reporting back is not enough: the agent must also exit cleanly.
                return Crashed(exit_code=exit_code, stderr_tail=stderr)

    async def close(self) -> None:
        process = self._process
        if process is None:
            return
        if process.returncode is None:
            process.kill()
        _ = await process.wait()
        if self._stderr is not None:
            _ = await self._stderr


class ProcessHarness:
    """Runs one fixture script for each Agent setup it offers."""

    def __init__(self, scripts: Sequence[tuple[AgentSetup, Path]]) -> None:
        self._scripts: list[tuple[AgentSetup, Path]] = list(scripts)

    async def list_agent_setups(self) -> list[AvailableAgentSetup]:
        # TODO(skeleton): no Quota or Price yet.
        return [AvailableAgentSetup(agent_setup=setup) for setup, _ in self._scripts]

    async def corrected_estimate(self, setup: AgentSetup, estimate: Estimate) -> Estimate:
        del setup
        # TODO(skeleton): the estimate passes through unchanged (ADR 0006).
        return estimate

    async def learn_from_attempt(self, setup: AgentSetup, estimate: Estimate, usage: Usage) -> None:
        del setup, estimate, usage
        # TODO(skeleton): learns nothing yet (ADR 0006).

    def start(
        self,
        setup: AgentSetup,
        environment: EnvironmentRef,
        instructions: str,
        envelope_schema: dict[str, JsonValue],
        session_id: str,
    ) -> ProcessSession:
        del envelope_schema
        [script] = [script for offered, script in self._scripts if offered == setup]
        return ProcessSession(script, environment, instructions, session_id)

    def resume(
        self, handle: ResumeHandle, environment: EnvironmentRef, message: str
    ) -> ProcessSession:
        del handle, environment, message
        # TODO(skeleton): resuming a session (ADR 0015).
        raise PathNotBuilt(None, "ADR 0015", "resuming a session")
