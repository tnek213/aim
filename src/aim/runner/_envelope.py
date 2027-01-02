"""The envelope the runner wraps around the caller's answer, and the Instructions that explain it
to the agent (ADR 0002, 0009)."""

from pathlib import PurePosixPath
from typing import Literal

from pydantic import BaseModel, Field, JsonValue, TypeAdapter, create_model

from aim.runner._model import Model
from aim.runner._request import Brief, VerifiedBy
from aim.runner._result import Assumption, Evidence, Handover


class AgentHandover(Model):
    """A Handover as the agent writes it. The runner adds the changed files."""

    did: str
    approach_still_right: bool
    problems: str
    next_step: str

    def with_changed_files(self, changed_files: list[PurePosixPath]) -> Handover:
        return Handover(
            did=self.did,
            approach_still_right=self.approach_still_right,
            problems=self.problems,
            next_step=self.next_step,
            changed_files=changed_files,
        )


class Envelope(Model):
    """What the agent reports back. The answer is checked against the caller's model
    separately, so this model needs no type parameter."""

    outcome: Literal["done", "needs_input", "gave_up", "start_over"]
    question: str | None = None
    handover: AgentHandover | None = None
    answer: JsonValue = None
    evidence: list[Evidence] = Field(default_factory=list)
    assumptions: list[Assumption] = Field(default_factory=list)


_JSON_OBJECT: TypeAdapter[dict[str, JsonValue]] = TypeAdapter(dict[str, JsonValue])


def envelope_schema(answer_model: type[BaseModel]) -> dict[str, JsonValue]:
    """The JSON Schema of the envelope, with the caller's answer model in it. Pydantic builds it
    as one model, so a caller's model named like one of the envelope's parts keeps its own."""
    typed = create_model("Envelope", __base__=Envelope, answer=(answer_model, None))
    schema = _JSON_OBJECT.validate_python(typed.model_json_schema())
    properties = schema["properties"]
    if isinstance(properties, dict):
        answer = properties["answer"]
        if isinstance(answer, dict):
            # The answer may be null, as when the agent needs input.
            default = answer.pop("default", None)
            properties["answer"] = {"anyOf": [answer, {"type": "null"}], "default": default}
    return schema


def _checker(verified_by: VerifiedBy) -> str:
    return "a human" if verified_by is VerifiedBy.HUMAN else "you"


_INSPECT = (
    "Inspect the environment first to see where the work stands. Then go on from it, or set "
    "outcome to start_over for a fresh start from the starting point."
)


def _going_on(earlier: Handover | None) -> str:
    """AIM's part on going on from an earlier Attempt (ADR 0009)."""
    if earlier is None:
        return f"""# Going on from an earlier attempt

An earlier attempt worked on this goal before you and left no handover. {_INSPECT}

"""
    changed = "\n".join(f"- {path}" for path in earlier.changed_files) or "none"
    still_right = "yes" if earlier.approach_still_right else "no"
    return f"""# Going on from an earlier attempt

An earlier attempt worked on this goal before you and left the handover below.
Weigh it rather than follow it: it may be wrong. {_INSPECT}

What it did and why: {earlier.did}

Its approach still looked right to it: {still_right}

Problems it had: {earlier.problems}

The next step it suggested: {earlier.next_step}

Files it changed:

{changed}

"""


def instructions(brief: Brief, earlier: Handover | None = None, *, later: bool = False) -> str:
    """The Brief verbatim, with its criteria numbered, inside AIM's own parts. A later Attempt
    also gets the part on going on, with the earlier Attempt's Handover if it left one."""
    criteria = "\n".join(
        f"{number}. {criterion.text} (checked by {_checker(criterion.verified_by)})"
        for number, criterion in enumerate(brief.acceptance_criteria, start=1)
    )
    going_on = _going_on(earlier) if later else ""
    return f"""# Goal

{brief.goal}

# Acceptance criteria

{criteria}

{going_on}# How to report back

End with the structured output. Set outcome to done when every criterion is met, with
evidence for each criterion by its number: how you checked it, by a command, a test or by
inspection. For a criterion checked by a human, use kind human and say what you prepared and
what the human should try. If a question has a reasonable answer that is cheap to undo, assume
it, go on, and list it under assumptions. Set outcome to needs_input only when no safe
assumption exists, with the question and a handover. Set outcome to gave_up, with a handover,
when you cannot reach the goal. Set outcome to start_over, with a handover, when the work so far
leads nowhere and you want a fresh start from the starting point.
"""
