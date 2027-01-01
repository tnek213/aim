"""Steps taken from the observed happy run in observed/happy.observed.jsonl. The envelope has
the fields the runner asks for now, which the observed run predates (kind, command,
assumptions)."""

from datetime import UTC, datetime
from decimal import Decimal
from pathlib import Path

from pydantic import JsonValue

from aim.runner import QuotaWindow
from aim.runner.adapters.fixture_kit import emit
from aim.runner.ports import Activity, QuotaObserved, UsageReported

COMMAND = "printf 'hi' > hello.txt && od -c hello.txt && wc -c hello.txt"

HOW_CHECKED = (
    "Wrote the file with printf 'hi' (no newline), then ran od -c, which showed the bytes 'h' "
    "'i' and nothing else, and wc -c reported 2 bytes. So hello.txt exists in the working "
    'directory and contains exactly "hi".'
)

# The result text of the observed run's last line. Claude Code repeats the structured output
# there as JSON.
FINAL_MESSAGE = '{"outcome":"done","question":null,"handover":null,"answer":{"summary":"Created hello.txt in /work containing exactly the two bytes \\"hi\\" (no trailing newline)."},"evidence":[{"criterion":1,"how_checked":"Wrote the file with printf \'hi\' (no newline), then ran od -c, which showed the bytes \'h\' \'i\' and nothing else, and wc -c reported 2 bytes. So hello.txt exists in the working directory and contains exactly \\"hi\\"."}]}'

HANDOVER: JsonValue = {
    "did": "Wrote hello.txt with printf and checked its bytes with od.",
    "approach_still_right": True,
    "problems": "None so far.",
    "next_step": "Check the file again and report done.",
}


def done_envelope(evidence: list[JsonValue]) -> JsonValue:
    return {
        "outcome": "done",
        "question": None,
        "handover": None,
        "answer": {
            "summary": (
                'Created hello.txt containing exactly the two bytes "hi" (no trailing newline).'
            )
        },
        "evidence": evidence,
        "assumptions": [],
    }


COMMAND_EVIDENCE: JsonValue = {
    "criterion": 1,
    "kind": "command",
    "command": COMMAND,
    "how_checked": HOW_CHECKED,
}


def write_hello() -> None:
    """The observed agent's first tool use and its result: it writes hello.txt and checks it."""
    emit(Activity(kind="tool_use", text=f"Bash: {COMMAND}"))
    _ = Path("hello.txt").write_text("hi")
    emit(UsageReported(input_tokens=17924, output_tokens=16))
    emit(
        QuotaObserved(
            windows=[
                QuotaWindow(
                    name="five_hour",
                    used_share=0.02,
                    resets_at=datetime.fromtimestamp(1798824000, UTC),
                ),
                QuotaWindow(
                    name="seven_day",
                    used_share=0.42,
                    resets_at=datetime.fromtimestamp(1799157600, UTC),
                ),
            ]
        )
    )
    emit(Activity(kind="tool_result", text="0000000   h   i\n0000002\n2 hello.txt"))


def final_usage() -> None:
    emit(UsageReported(input_tokens=36076, output_tokens=463, cost=Decimal("0.00404112")))
