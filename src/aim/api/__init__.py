"""The `aim-server` command: a REST server that starts Task runs, reports their status and
result, streams their events and cancels them (ADR 0011)."""

from aim.api._app import create_app, run

__all__ = ["create_app", "run"]
