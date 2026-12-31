"""
markets.py - Reads markets.json, the one list of markets. The website reads the same file.

To add a market, see docs/trade-learn.md. A market that is switched on must have every
value filled in: a missing cost would make the results look better than they are.
"""
import json
from dataclasses import dataclass
from pathlib import Path

import pandas as pd

TIMEFRAMES = {"1h": pd.Timedelta(hours=1), "4h": pd.Timedelta(hours=4), "1d": pd.Timedelta(days=1)}
_FILE = Path(__file__).with_name("markets.json")
_COSTS = ("feePercent", "spread", "slippagePercent", "overnightCostPercent")


@dataclass(frozen=True)
class Market:
    id: str
    name: str
    symbol: str
    enabled: bool
    source: dict | None
    hours: dict
    timeframe: str
    decimals: int
    fee: float          # part of the trade value, per side (0.001 = 0.1%)
    spread: float       # in price units, buy price minus sell price
    slippage: float     # part of the price, per side
    overnight: float    # part of the trade value, per night
    strategy: dict | None

    @property
    def candle(self) -> pd.Timedelta:
        return TIMEFRAMES[self.timeframe]


def parse(raw: dict) -> Market:
    if raw["timeframe"] not in TIMEFRAMES:
        raise ValueError(f"{raw['id']}: unknown timeframe {raw['timeframe']}")
    if raw["enabled"]:
        missing = [k for k in (*_COSTS, "dataSource", "strategy", "minimumOrder") if raw.get(k) is None]
        if missing:
            raise ValueError(f"{raw['id']} is switched on, but these settings are empty: {', '.join(missing)}")
        if any(raw[k] < 0 for k in _COSTS):
            raise ValueError(f"{raw['id']}: costs can't be negative")
    return Market(
        id=raw["id"], name=raw["name"], symbol=raw["symbol"], enabled=raw["enabled"],
        source=raw["dataSource"], hours=raw["tradingHours"], timeframe=raw["timeframe"],
        decimals=raw["priceDecimals"], fee=(raw["feePercent"] or 0) / 100, spread=raw["spread"] or 0,
        slippage=(raw["slippagePercent"] or 0) / 100, overnight=(raw["overnightCostPercent"] or 0) / 100,
        strategy=raw["strategy"],
    )


def load_markets() -> dict[str, Market]:
    return {raw["id"]: parse(raw) for raw in json.loads(_FILE.read_text())}


def enabled_markets() -> list[Market]:
    return [m for m in load_markets().values() if m.enabled]
