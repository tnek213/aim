"""The schema the agent reports back in holds the caller's answer model intact."""

from pydantic import BaseModel, JsonValue

from aim.runner._envelope import envelope_schema


class Evidence(BaseModel):
    """A caller's own model that shares a name with a part of the envelope."""

    screenshot: str


class Report(BaseModel):
    evidence: Evidence


def _walk(value: JsonValue) -> list[str]:
    match value:
        case dict():
            return [*value.keys(), *(k for v in value.values() for k in _walk(v))]
        case list():
            return [k for v in value for k in _walk(v)]
        case _:
            return []


def test_a_caller_model_named_like_an_envelope_part_keeps_its_fields() -> None:
    keys = _walk(envelope_schema(Report))

    assert "screenshot" in keys
    assert "how_checked" in keys
