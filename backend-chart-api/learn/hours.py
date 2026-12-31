"""
hours.py - When is a market open?

"always": day and night, every day (Bitcoin).
"weekly": opens and closes once a week, with an optional daily break (gold). Times are in the
market's own time zone, so summer and winter time are handled. Public holidays are not listed:
on those days there are simply no new candles.
"""
from datetime import time

import pandas as pd

_DAYS = ("mon", "tue", "wed", "thu", "fri", "sat", "sun")
_STEP = pd.Timedelta(minutes=30)


def _clock(text: str) -> time:
    return time.fromisoformat(text)


def _minute_of_week(day: int, clock: time) -> int:
    return day * 1440 + clock.hour * 60 + clock.minute


def is_open(hours: dict, moment: pd.Timestamp) -> bool:
    if hours["type"] == "always":
        return True
    local = moment.tz_convert(hours["timezone"])
    now = _minute_of_week(local.weekday(), local.time())
    opens, closes = (_minute_of_week(_DAYS.index(hours[k]["day"]), _clock(hours[k]["time"])) for k in ("opens", "closes"))
    in_week = opens <= now < closes if opens < closes else now >= opens or now < closes
    pause = hours.get("dailyBreak")
    in_break = bool(pause) and _clock(pause["from"]) <= local.time() < _clock(pause["to"])
    return in_week and not in_break


def open_time(hours: dict, start: pd.Timestamp, end: pd.Timestamp) -> pd.Timedelta:
    """How long the market was open between two moments (to the nearest half hour, at most 14 days back)."""
    if hours["type"] == "always":
        return max(end - start, pd.Timedelta(0))
    start = max(start, end - pd.Timedelta(days=14))
    steps = pd.date_range(start, end, freq=_STEP, inclusive="left")
    return _STEP * sum(is_open(hours, s) for s in steps)


def nights(hours: dict, start: pd.Timestamp, end: pd.Timestamp) -> int:
    """Nights a trade was held, weekends included (brokers charge those on another day of the week)."""
    zone = hours.get("timezone", "UTC")
    return (end.tz_convert(zone).date() - start.tz_convert(zone).date()).days
