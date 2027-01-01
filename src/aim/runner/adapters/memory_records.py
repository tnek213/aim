from pydantic import JsonValue

from aim.runner import Attempt, Brief, Outcome, TaskRunId
from aim.runner.ports import TaskRunRecord


class InMemoryRecordStore:
    """Keeps records for as long as the process lives.

    TODO(skeleton): each process knows only its own Task runs until the SQLite store (ADR 0012).
    """

    def __init__(self) -> None:
        self._runs: dict[TaskRunId, TaskRunRecord] = {}
        self.transcripts: dict[str, list[JsonValue]] = {}

    async def create_task_run(self, task_run_id: TaskRunId, brief: Brief) -> None:
        self._runs[task_run_id] = TaskRunRecord(
            task_run_id=task_run_id, brief=brief, attempts=[], outcome=None
        )

    async def write_attempt(self, task_run_id: TaskRunId, attempt: Attempt) -> None:
        run = self._runs[task_run_id]
        others = [a for a in run.attempts if a.number != attempt.number]
        attempts = sorted([*others, attempt], key=lambda a: a.number)
        self._runs[task_run_id] = run.model_copy(update={"attempts": attempts})

    async def append_transcript(self, transcript_id: str, line: JsonValue) -> None:
        self.transcripts.setdefault(transcript_id, []).append(line)

    async def finish_task_run(self, task_run_id: TaskRunId, outcome: Outcome) -> None:
        self._runs[task_run_id] = self._runs[task_run_id].model_copy(update={"outcome": outcome})

    async def record_error(self, task_run_id: TaskRunId, message: str) -> None:
        self._runs[task_run_id] = self._runs[task_run_id].model_copy(update={"error": message})

    async def get_task_run(self, task_run_id: TaskRunId) -> TaskRunRecord | None:
        return self._runs.get(task_run_id)
