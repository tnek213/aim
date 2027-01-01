"""The `aim` command: runs a Task run and prints its progress and result (ADR 0011)."""

import argparse
import asyncio
import sys
from collections.abc import Sequence
from pathlib import Path

from pydantic import ValidationError

from aim.runner import (
    AgentActivity,
    AgentRunner,
    AgentSetup,
    AttemptEnded,
    AttemptStarted,
    Brief,
    Criterion,
    Done,
    PlannedSetup,
    Summary,
    TaskRunEnded,
    TaskRunEvent,
    TaskRunRequest,
    TaskRunResult,
    TaskRunStarted,
    VerifiedBy,
)
from aim.runner.adapters.clocks import SystemClock
from aim.runner.adapters.memory_records import InMemoryRecordStore
from aim.runner.adapters.process_harness import FAKE_SETUP, ProcessHarness, fixture
from aim.runner.adapters.temp_folder_environments import TempFolderEnvironments

EXIT_DONE = 0
EXIT_OTHER_OUTCOME = 1
EXIT_ERRORED = 2


class _Args(argparse.Namespace):
    """The parsed arguments, typed."""

    def __init__(self) -> None:
        super().__init__()
        self.command: str = ""
        self.goal: str = ""
        self.criterion: list[str] = []
        self.human_criterion: list[str] = []
        self.folder: Path | None = None


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="aim", description="Run AI coding agents on tasks.")
    commands = parser.add_subparsers(dest="command", required=True)
    _ = commands.add_parser("setups", help="list the agent setups available now")
    run = commands.add_parser("run", help="run one task run and wait for its result")
    _ = run.add_argument("--goal", required=True, help="what the agent should reach")
    _ = run.add_argument(
        "--criterion", action="append", default=[], help="an acceptance criterion an agent checks"
    )
    _ = run.add_argument(
        "--human-criterion", action="append", default=[], help="a criterion a human verifies"
    )
    _ = run.add_argument("--folder", type=Path, help="a folder to copy as the starting point")
    return parser


def _setup_text(setup: AgentSetup) -> str:
    effort = f" ({setup.effort})" if setup.effort is not None else ""
    return f"{setup.harness} {setup.account_id} {setup.model}{effort}"


def _event_text(event: TaskRunEvent) -> str | None:
    match event:
        case TaskRunStarted():
            return f"task run {event.task_run_id} started"
        case AttemptStarted():
            return f"attempt {event.number}: {_setup_text(event.agent_setup)}"
        case AgentActivity():
            return f"  {event.kind}: {event.text.splitlines()[0] if event.text else ''}"
        case AttemptEnded():
            return f"attempt {event.attempt.number} ended: {event.attempt.status.value}"
        case TaskRunEnded():
            return f"ended: {event.outcome.value}"
        case _:
            return None


def _result_text(result: TaskRunResult[Summary], brief: Brief) -> str:
    lines = [f"outcome: {result.outcome.value}"]
    if isinstance(result, Done):
        lines.append(f"summary: {result.answer.summary}")
        for evidence in result.evidence:
            criterion = brief.acceptance_criteria[evidence.criterion - 1].text
            lines.append(f"criterion {evidence.criterion}: {criterion}")
            lines.append(f"  checked by {evidence.kind.value}: {evidence.how_checked}")
    lines.append(f"work is in {result.environment.path}")
    return "\n".join(lines)


def _runner(environments: TempFolderEnvironments) -> AgentRunner:
    # TODO(skeleton): one fake harness running the happy fixture, no real harness yet.
    return AgentRunner(
        harness=ProcessHarness([(FAKE_SETUP, fixture("happy"))]),
        environments=environments,
        records=InMemoryRecordStore(),
        clock=SystemClock(),
    )


async def _setups() -> int:
    # TODO(skeleton): print each setup's Quota and Price once harnesses report them.
    for available in await _runner(TempFolderEnvironments()).list_agent_setups():
        print(_setup_text(available.agent_setup))
    return EXIT_DONE


async def _run(goal: str, criteria: list[Criterion], folder: Path | None) -> int:
    try:
        brief = Brief(goal=goal, acceptance_criteria=criteria)
    except ValidationError as error:
        print(f"aim: {error.errors()[0]['msg']}", file=sys.stderr)
        return EXIT_ERRORED
    environments = TempFolderEnvironments()
    request = TaskRunRequest[Summary](
        brief=brief,
        output_schema=Summary,
        environment=environments.make(folder),
        # TODO(skeleton): empty Estimate and Limits and no wait until the Planner exists.
        agent_setups=[PlannedSetup(agent_setup=FAKE_SETUP)],
    )
    task_run = _runner(environments).start(request)
    try:
        async for event in task_run.events():
            text = _event_text(event)
            if text is not None:
                print(text, flush=True)
        result = await task_run.result()
    except Exception as error:
        print(f"aim: error: {error}", file=sys.stderr)
        return EXIT_ERRORED
    print(_result_text(result, brief))
    return EXIT_DONE if isinstance(result, Done) else EXIT_OTHER_OUTCOME


def main(argv: Sequence[str] | None = None) -> int:
    args = _parser().parse_args(argv, namespace=_Args())
    if args.command == "setups":
        return asyncio.run(_setups())
    criteria = [Criterion(text=text) for text in args.criterion] + [
        Criterion(text=text, verified_by=VerifiedBy.HUMAN) for text in args.human_criterion
    ]
    return asyncio.run(_run(args.goal, criteria, args.folder))


def run() -> None:
    sys.exit(main())
