"""The `aim-server` command: a REST server that starts Task runs, reports their status and
result, streams their events and cancels them (ADR 0011)."""

import asyncio
from collections.abc import AsyncIterator
from pathlib import Path
from typing import Annotated, Literal
from uuid import UUID

import uvicorn
from fastapi import FastAPI, Header, HTTPException, Request
from fastapi.responses import JSONResponse, StreamingResponse
from pydantic import BaseModel

from aim.runner import (
    AgentRunner,
    AvailableAgentSetup,
    Brief,
    Ended,
    Errored,
    InvalidTaskRunRequest,
    PathNotBuilt,
    PlannedSetup,
    Running,
    Summary,
    TaskRun,
    TaskRunRequest,
    TaskRunResult,
)
from aim.runner.adapters.clocks import SystemClock
from aim.runner.adapters.memory_records import InMemoryRecordStore
from aim.runner.adapters.process_harness import FAKE_SETUP, ProcessHarness, fixture
from aim.runner.adapters.temp_folder_environments import TempFolderEnvironments


class StartTaskRun(BaseModel):
    brief: Brief
    folder: Path | None = None


class Started(BaseModel):
    task_run_id: UUID


class RunningStatus(BaseModel):
    status: Literal["running"] = "running"
    attempt: int | None


class EndedStatus(BaseModel):
    status: Literal["ended"] = "ended"
    result: TaskRunResult[Summary]


class ErroredStatus(BaseModel):
    status: Literal["errored"] = "errored"
    message: str


def create_app() -> FastAPI:
    """The app with its adapters, built where the server starts (ADR 0011)."""
    environments = TempFolderEnvironments()
    # TODO(skeleton): one fake harness running the happy fixture, no real harness yet.
    runner = AgentRunner(
        harness=ProcessHarness([(FAKE_SETUP, fixture("happy"))]),
        environments=environments,
        records=InMemoryRecordStore(),
        clock=SystemClock(),
    )
    # TODO(skeleton): only the Task runs this process started are known (other ids give 404)
    # until the SQLite store (ADR 0012).
    task_runs: dict[UUID, TaskRun[Summary]] = {}
    app = FastAPI(title="AIM")

    @app.exception_handler(InvalidTaskRunRequest)
    async def _invalid(request: Request, error: InvalidTaskRunRequest) -> JSONResponse:
        del request
        return JSONResponse(status_code=422, content={"detail": str(error)})

    def find(task_run_id: UUID) -> TaskRun[Summary]:
        task_run = task_runs.get(task_run_id)
        if task_run is None:
            raise HTTPException(status_code=404, detail="no such task run")
        return task_run

    @app.post("/task-runs", status_code=202)
    async def start(body: StartTaskRun) -> Started:
        try:
            # Copying a folder is slow file work, kept off the event loop.
            environment = await asyncio.to_thread(environments.make, body.folder)
        except (OSError, ValueError) as error:
            raise HTTPException(status_code=422, detail=str(error)) from error
        request = TaskRunRequest[Summary](
            brief=body.brief,
            output_schema=Summary,
            environment=environment,
            # TODO(skeleton): empty Estimate and Limits and no wait until the Planner exists.
            agent_setups=[PlannedSetup(agent_setup=FAKE_SETUP)],
        )
        task_run = runner.start(request)
        task_runs[task_run.id] = task_run
        return Started(task_run_id=task_run.id)

    @app.get("/task-runs/{task_run_id}")
    async def status(task_run_id: UUID) -> RunningStatus | EndedStatus | ErroredStatus:
        task_run = find(task_run_id)
        match task_run.status:
            case Running(attempt=attempt):
                return RunningStatus(attempt=attempt)
            case Ended():
                return EndedStatus(result=await task_run.result())
            case Errored(message=message):
                return ErroredStatus(message=message)

    @app.get("/task-runs/{task_run_id}/events")
    async def events(
        task_run_id: UUID, last_event_id: Annotated[int | None, Header(ge=0)] = None
    ) -> StreamingResponse:
        """Server-sent events. A client that reconnects gets those after Last-Event-ID."""
        task_run = find(task_run_id)

        async def stream() -> AsyncIterator[str]:
            try:
                async for event in task_run.events(
                    after=-1 if last_event_id is None else last_event_id
                ):
                    data = event.model_dump_json()
                    yield f"id: {event.seq}\nevent: {event.type}\ndata: {data}\n\n"
            except Exception as error:
                message = ErroredStatus(message=str(error)).model_dump_json()
                yield f"event: error\ndata: {message}\n\n"

        return StreamingResponse(stream(), media_type="text/event-stream")

    @app.post("/task-runs/{task_run_id}/cancel", status_code=202)
    async def cancel(task_run_id: UUID) -> None:
        try:
            await find(task_run_id).cancel()
        except PathNotBuilt as error:
            raise HTTPException(status_code=501, detail=str(error)) from error

    @app.get("/agent-setups")
    async def agent_setups() -> list[AvailableAgentSetup]:
        return await runner.list_agent_setups()

    return app


def run() -> None:
    uvicorn.run(create_app(), host="127.0.0.1", port=8000)
