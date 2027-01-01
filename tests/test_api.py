"""The REST server, wired to the fake adapters."""

import tempfile
import time
from collections.abc import Iterator

import pytest
from fastapi.testclient import TestClient
from pydantic import JsonValue, TypeAdapter

from aim.api import create_app

BRIEF: JsonValue = {
    "goal": 'Create hello.txt containing exactly "hi"',
    "acceptance_criteria": [{"text": "hello.txt contains exactly hi"}],
}

_OBJECT: TypeAdapter[dict[str, JsonValue]] = TypeAdapter(dict[str, JsonValue])


@pytest.fixture
def client() -> Iterator[TestClient]:
    with TestClient(create_app()) as client:
        yield client


def start(client: TestClient, brief: JsonValue = BRIEF) -> str:
    response = client.post("/task-runs", json={"brief": brief})
    assert response.status_code == 202
    task_run_id = _OBJECT.validate_python(response.json())["task_run_id"]
    assert isinstance(task_run_id, str)
    return task_run_id


def status_when_ended(client: TestClient, task_run_id: str) -> dict[str, JsonValue]:
    deadline = time.monotonic() + 10
    while True:
        status = _OBJECT.validate_python(client.get(f"/task-runs/{task_run_id}").json())
        if status["status"] != "running" or time.monotonic() > deadline:
            return status
        time.sleep(0.05)


def sse_events(text: str) -> list[dict[str, str]]:
    events: list[dict[str, str]] = []
    for block in text.strip().split("\n\n"):
        fields = dict(line.split(": ", 1) for line in block.splitlines())
        events.append(fields)
    return events


def test_a_started_task_run_ends_done_with_its_result(client: TestClient) -> None:
    task_run_id = start(client)

    status = status_when_ended(client, task_run_id)

    assert status["status"] == "ended"
    result = _OBJECT.validate_python(status["result"])
    assert result["outcome"] == "done"
    assert result["task_run_id"] == task_run_id


def test_events_stream_as_server_sent_events(client: TestClient) -> None:
    task_run_id = start(client)

    events = sse_events(client.get(f"/task-runs/{task_run_id}/events").text)

    assert [e["id"] for e in events] == [str(n) for n in range(8)]
    assert events[-1]["event"] == "task_run_ended"


def test_a_reconnecting_client_gets_the_events_after_last_event_id(client: TestClient) -> None:
    task_run_id = start(client)
    _ = status_when_ended(client, task_run_id)

    response = client.get(f"/task-runs/{task_run_id}/events", headers={"Last-Event-ID": "5"})

    assert [e["id"] for e in sse_events(response.text)] == ["6", "7"]


def test_an_error_in_the_runner_shows_in_status_and_events(client: TestClient) -> None:
    # Awaiting verification is a path not built yet, so the runner errors.
    brief: JsonValue = {
        "goal": "Make a friendly greeting",
        "acceptance_criteria": [
            {"text": "hello.txt contains exactly hi"},
            {"text": "the greeting feels friendly", "verified_by": "human"},
        ],
    }
    task_run_id = start(client, brief)

    status = status_when_ended(client, task_run_id)
    events = sse_events(client.get(f"/task-runs/{task_run_id}/events").text)

    assert status["status"] == "errored"
    assert events[-1]["event"] == "error"


def test_a_negative_last_event_id_is_refused(client: TestClient) -> None:
    task_run_id = start(client)

    response = client.get(f"/task-runs/{task_run_id}/events", headers={"Last-Event-ID": "-2"})

    assert response.status_code == 422


def test_a_folder_that_holds_the_environments_is_refused(client: TestClient) -> None:
    response = client.post("/task-runs", json={"brief": BRIEF, "folder": tempfile.gettempdir()})

    assert response.status_code == 422


def test_an_invalid_brief_is_refused(client: TestClient) -> None:
    response = client.post("/task-runs", json={"brief": {"goal": "", "acceptance_criteria": []}})

    assert response.status_code == 422


def test_an_unknown_task_run_is_not_found(client: TestClient) -> None:
    response = client.get("/task-runs/00000000-0000-0000-0000-000000000000")

    assert response.status_code == 404


def test_cancel_is_not_built_yet(client: TestClient) -> None:
    task_run_id = start(client)

    response = client.post(f"/task-runs/{task_run_id}/cancel")

    assert response.status_code == 501


def test_agent_setups_are_listed(client: TestClient) -> None:
    response = client.get("/agent-setups")

    assert response.status_code == 200
    assert response.json() == [
        {
            "agent_setup": {
                "harness": "fake",
                "account_id": "local",
                "model": "fake-model",
                "effort": "low",
            },
            "quota": None,
            "price": None,
        }
    ]
