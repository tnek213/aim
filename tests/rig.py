"""The test rig: a runner wired to the fake adapters (ADR 0011, 0018)."""

import asyncio
from collections.abc import Callable, Coroutine, Sequence
from dataclasses import dataclass

from aim.runner import (
    AgentRunner,
    AgentSetup,
    Brief,
    Criterion,
    EnvironmentRef,
    PlannedSetup,
    Summary,
    TaskRunRequest,
    VerifiedBy,
)
from aim.runner.adapters.clocks import FakeClock
from aim.runner.adapters.memory_records import InMemoryRecordStore
from aim.runner.adapters.process_harness import FAKE_SETUP, ProcessHarness, fixture
from aim.runner.adapters.temp_folder_environments import TempFolderEnvironments

OTHER_SETUP = AgentSetup(harness="fake", account_id="local", model="other-model", effort=None)

CRITERION = "hello.txt exists in the working folder and contains exactly the two bytes hi"


@dataclass
class Rig:
    """A runner wired to the fake adapters, with each adapter at hand."""

    runner: AgentRunner
    records: InMemoryRecordStore
    environments: TempFolderEnvironments
    clock: FakeClock
    environment: EnvironmentRef

    def remove_environment(self) -> None:
        asyncio.run(self.environments.remove(self.environment))

    def request(
        self,
        *setups: AgentSetup,
        human_criterion: str | None = None,
        planned: list[PlannedSetup] | None = None,
    ) -> TaskRunRequest[Summary]:
        criteria = [Criterion(text=CRITERION)]
        if human_criterion is not None:
            criteria.append(Criterion(text=human_criterion, verified_by=VerifiedBy.HUMAN))
        return TaskRunRequest[Summary](
            brief=Brief(
                goal='Create hello.txt containing exactly "hi"', acceptance_criteria=criteria
            ),
            output_schema=Summary,
            environment=self.environment,
            agent_setups=planned
            if planned is not None
            else [PlannedSetup(agent_setup=s) for s in setups or (FAKE_SETUP,)],
        )


def run[R](scenario: Callable[[], Coroutine[None, None, R]]) -> R:
    return asyncio.run(scenario())


def make_rig(scripts: Sequence[tuple[AgentSetup, str]]) -> Rig:
    """A Rig whose harness runs the named fixture script for each Agent setup."""
    environments = TempFolderEnvironments()
    records = InMemoryRecordStore()
    clock = FakeClock()
    harness = ProcessHarness([(setup, fixture(name)) for setup, name in scripts])
    return Rig(
        runner=AgentRunner(
            harness=harness, environments=environments, records=records, clock=clock
        ),
        records=records,
        environments=environments,
        clock=clock,
        environment=environments.make(),
    )


type RigFor = Callable[[Sequence[tuple[AgentSetup, str]]], Rig]
