"""The schema the runner gives the harness to report back in holds the caller's answer model
intact."""

from pydantic import BaseModel, JsonValue
from rig import RigFor, run

from aim.runner import (
    AgentRunner,
    AgentSetup,
    AvailableAgentSetup,
    Done,
    EnvironmentRef,
    Estimate,
    ResumeHandle,
    Summary,
    TaskRunRequest,
    TaskRunResult,
    Usage,
)
from aim.runner.adapters.process_harness import (
    FAKE_SETUP,
    ProcessHarness,
    ProcessSession,
    fixture,
)


class Evidence(BaseModel):
    """A caller's own model that shares a name with a part of the envelope."""

    screenshot: str


class Report(Summary):
    evidence: Evidence | None = None


class SchemaRecordingHarness:
    """Runs the happy fixture script and keeps each envelope schema the runner starts it with."""

    def __init__(self) -> None:
        self._harness: ProcessHarness = ProcessHarness([(FAKE_SETUP, fixture("happy"))])
        self.schemas: list[dict[str, JsonValue]] = []

    async def list_agent_setups(self) -> list[AvailableAgentSetup]:
        return await self._harness.list_agent_setups()

    async def corrected_estimate(self, setup: AgentSetup, estimate: Estimate) -> Estimate:
        return await self._harness.corrected_estimate(setup, estimate)

    async def learn_from_attempt(self, setup: AgentSetup, estimate: Estimate, usage: Usage) -> None:
        await self._harness.learn_from_attempt(setup, estimate, usage)

    def start(
        self,
        setup: AgentSetup,
        environment: EnvironmentRef,
        instructions: str,
        envelope_schema: dict[str, JsonValue],
        session_id: str,
    ) -> ProcessSession:
        self.schemas.append(envelope_schema)
        return self._harness.start(setup, environment, instructions, envelope_schema, session_id)

    def resume(
        self, handle: ResumeHandle, environment: EnvironmentRef, message: str
    ) -> ProcessSession:
        return self._harness.resume(handle, environment, message)


def _walk(value: JsonValue) -> list[str]:
    match value:
        case dict():
            return [*value.keys(), *(k for v in value.values() for k in _walk(v))]
        case list():
            return [k for v in value for k in _walk(v)]
        case _:
            return []


def test_a_caller_model_named_like_an_envelope_part_keeps_its_fields(rig_for: RigFor) -> None:
    rig = rig_for([(FAKE_SETUP, "happy")])
    harness = SchemaRecordingHarness()
    runner = AgentRunner(
        harness=harness, environments=rig.environments, records=rig.records, clock=rig.clock
    )
    base = rig.request()
    request = TaskRunRequest[Report](
        brief=base.brief,
        output_schema=Report,
        environment=base.environment,
        agent_setups=base.agent_setups,
    )

    async def scenario() -> TaskRunResult[Report]:
        return await runner.start(request).result()

    assert isinstance(run(scenario), Done)
    [schema] = harness.schemas
    keys = _walk(schema)
    assert "screenshot" in keys
    assert "how_checked" in keys
