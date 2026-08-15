from __future__ import annotations

from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo


def now(tz_name: str) -> datetime:
    if tz_name == "local":
        return datetime.now().astimezone()
    return datetime.now(ZoneInfo(tz_name))


def parse_date(value: str | None, tz_name: str) -> datetime:
    if not value:
        return now(tz_name)
    return datetime.strptime(value, "%Y-%m-%d").replace(tzinfo=now(tz_name).tzinfo)


def iso(value: datetime) -> str:
    return value.isoformat(timespec="seconds")


def next_review(result: str, current: datetime) -> datetime:
    days = {"forgot": 1, "vague": 2, "remembered": 4, "mastered": 7}[result]
    return current + timedelta(days=days)
