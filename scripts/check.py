"""Runs every check of the repo, the same way locally, in the pre-push hook and in CI.

    check          run all checks side by side
    check --fix    let the tools fix what they can first, then run all checks

A passing check prints one line, a failing one also prints its output. The exit code is 1 when
any check fails. Keep the whole run fast (about 30 seconds at most), since it runs before every
push.
"""

import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MARKDOWNLINT = ["python", "scripts/markdownlint.py"]


@dataclass(frozen=True)
class Check:
    name: str
    command: list[str]
    fix: list[str] | None = None


CHECKS = [
    Check("lock", ["uv", "lock", "--check"], ["uv", "lock"]),
    Check("lint", ["ruff", "check"], ["ruff", "check", "--fix"]),
    # Nothing reaches a private part, and a noqa comment cannot excuse it, only an exception in
    # pyproject.toml (ADR 0019). PLC2701 is a preview rule, so preview is on for this run only.
    Check(
        "private parts",
        ["ruff", "check", "--preview", "--ignore-noqa", "--select", "PLC2701,SLF001"],
    ),
    Check("format", ["ruff", "format", "--check"], ["ruff", "format"]),
    Check("types (ty)", ["ty", "check"]),
    Check("types (basedpyright)", ["basedpyright"]),
    Check("imports", ["lint-imports", "--no-cache"]),
    Check("markdown", MARKDOWNLINT, [*MARKDOWNLINT, "--fix"]),
    Check("tests", ["pytest", "--quiet"]),
    Check("docs", ["python", "scripts/docs-site.py", "build"]),
]


@dataclass(frozen=True)
class Result:
    check: Check
    passed: bool
    seconds: float
    output: str


def run(check: Check) -> Result:
    start = time.monotonic()
    done = subprocess.run(
        check.command,
        cwd=ROOT,
        stdin=subprocess.DEVNULL,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        check=False,
    )
    return Result(check, done.returncode == 0, time.monotonic() - start, done.stdout.strip())


def fix() -> None:
    for check in CHECKS:
        if check.fix is not None:
            print(f"fixing: {check.name}", flush=True)
            _ = subprocess.run(check.fix, cwd=ROOT, stdin=subprocess.DEVNULL, check=False)


def main() -> int:
    args = sys.argv[1:]
    if args not in ([], ["--fix"]):
        print("usage: check [--fix]", file=sys.stderr)
        return 2
    if args:
        fix()

    start = time.monotonic()
    with ThreadPoolExecutor(max_workers=len(CHECKS)) as pool:
        results = list(pool.map(run, CHECKS))

    for result in results:
        mark = "ok  " if result.passed else "FAIL"
        print(f"{mark} {result.check.name} ({result.seconds:.1f}s)")
    failed = [result for result in results if not result.passed]
    for result in failed:
        print(f"\n--- {result.check.name}: {' '.join(result.check.command)}\n{result.output}")

    total = time.monotonic() - start
    if failed:
        names = ", ".join(result.check.name for result in failed)
        print(f"\n{len(failed)} of {len(results)} checks failed in {total:.1f}s: {names}")
        if any(result.check.fix is not None for result in failed):
            print("check --fix fixes what the tools can")
        return 1
    print(f"\nall {len(results)} checks passed in {total:.1f}s")
    return 0


if __name__ == "__main__":
    sys.exit(main())
