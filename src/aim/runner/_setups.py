from datetime import datetime, timedelta
from decimal import Decimal
from enum import StrEnum

from aim.runner._model import Model


class AgentSetup(Model):
    """One complete choice of Harness, Account, model and effort. The effort is None only for
    a model that has none, never to mean the harness default."""

    harness: str
    account_id: str
    model: str
    effort: str | None


class Limits(Model):
    """What one Attempt may spend. None means no limit."""

    time: timedelta | None = None
    tokens: int | None = None
    money: Decimal | None = None
    quota_share: float | None = None


class Estimate(Model):
    """What the Planner expects one Attempt to take. None means not estimated."""

    time: timedelta | None = None
    tokens: int | None = None
    money: Decimal | None = None
    quota_share: float | None = None


class ResumeHandle(Model):
    """What resumes an agent's session. The runner picks the session id before the Attempt
    starts, so a crash still leaves a handle (ADR 0015)."""

    agent_setup: AgentSetup
    session_id: str


class QuotaSource(StrEnum):
    REPORTED = "reported"
    ESTIMATED = "estimated"


class QuotaWindow(Model):
    name: str
    used_share: float
    resets_at: datetime


class Quota(Model):
    source: QuotaSource
    windows: list[QuotaWindow]


class Price(Model):
    usd_per_mtok_input: Decimal
    usd_per_mtok_output: Decimal


class AvailableAgentSetup(Model):
    """An Agent setup that is available right now, with its Quota and Price when known."""

    agent_setup: AgentSetup
    quota: Quota | None = None
    price: Price | None = None
