"""Trade Learn: rules, costs, opening hours, storage, Telegram and API. Made-up prices only (no internet)."""
import json
from dataclasses import replace

import numpy as np
import pandas as pd
import psycopg
import pytest
import requests
from fastapi.testclient import TestClient

from learn import adapters, bot, telegram as telegram_module
from learn.adapters import SourceError, check_candles, get_with_retry
from learn.backtest import drawdown, report, run
from learn.engine import Close, Trade, check_close, net_return, open_trade
from learn.hours import is_open, nights, open_time
from learn.markets import _FILE, load_markets, parse
from learn.messages import message
from learn.store import MemoryStore, Store
from learn.telegram import Refused, Telegram, Unknown

BTC = load_markets()["btc-usdt"]
FREE = replace(BTC, fee=0, spread=0, slippage=0)
T0 = pd.Timestamp("2025-01-01", tz="UTC")
H4 = pd.Timedelta(hours=4)

# SAMPLE costs for the tests, not real gold prices or costs
GOLD_RAW = next(m for m in json.loads(_FILE.read_text()) if m["id"] == "xau-usd") | {
    "enabled": True, "dataSource": {"adapter": "test", "symbol": "XAUUSD"}, "minimumOrder": 1, "feePercent": 0.01,
    "spread": 0.3, "slippagePercent": 0.01, "overnightCostPercent": 0.02, "strategy": BTC.strategy}
GOLD = parse(GOLD_RAW)


def ts(text):
    return pd.Timestamp(text, tz="America/New_York").tz_convert("UTC")


def candle(o, h, l, c):
    return {"Open": o, "High": h, "Low": l, "Close": c}


def waves(market=BTC, n=1500, seed=4):
    """Made-up candles with long waves, so the averages cross many times."""
    rng = np.random.default_rng(seed)
    times = pd.date_range(T0, periods=n * 2, freq="4h")
    times = pd.DatetimeIndex([t for t in times if is_open(market.hours, t)])[:n]
    close = 2000 + 150 * np.sin(np.arange(n) / 14) + np.cumsum(rng.normal(0, 6, n))
    open_ = np.concatenate([[close[0]], close[:-1]]) + rng.normal(0, 3, n)
    df = pd.DataFrame({"Open": open_, "High": np.maximum(open_, close) + rng.uniform(1, 12, n),
                       "Low": np.minimum(open_, close) - rng.uniform(1, 12, n), "Close": close}, index=times)
    df["closed"] = True
    return df


def trade(market=FREE, entry=100.0, stop=90.0, target=120.0):
    return Trade(market.id, T0, T0 + H4, entry, stop, target, "test")


# ---- one trade ----------------------------------------------------------------------------
def test_stop_and_target_distance():
    t = open_trade(BTC, T0, {"atr": 100.0, "reason": "x"}, T0 + H4, 50_000)
    assert t.entry == pytest.approx(50_000 * 1.0005 + 0.005)    # paid more, because of slippage and spread
    assert t.entry - t.stop == pytest.approx(200)
    assert t.target - t.entry == pytest.approx(400)


def test_no_trade_without_movement_or_with_stop_below_zero():
    for atr in (0.0, float("nan"), 60.0):
        assert open_trade(FREE, T0, {"atr": atr, "reason": "x"}, T0, 100) is None


@pytest.mark.parametrize("prices, outcome, exit_", [
    (candle(100, 121, 95, 110), "target", 120),
    (candle(100, 110, 89, 95), "stop", 90),
    (candle(100, 125, 85, 110), "stop", 90),    # both in one candle: a loss
    (candle(80, 125, 75, 110), "stop", 80),     # opened below the stop: the worse price
    (candle(130, 135, 125, 130), "target", 120),
])
def test_how_a_trade_closes(prices, outcome, exit_):
    closed = check_close(FREE, trade(), T0 + H4, prices)
    assert (closed.outcome, closed.exit) == (outcome, exit_)


def test_trade_stays_open_between_stop_and_target():
    assert check_close(FREE, trade(), T0 + H4, candle(100, 119, 91, 100)) is None


def test_costs_are_taken_off():
    assert net_return(BTC, 100, 100, 0) == pytest.approx(0.999 / 1.001 - 1)
    assert net_return(GOLD, 100, 100, 3) == pytest.approx(0.9999 / 1.0001 - 1 - 3 * 0.0002)
    full = check_close(BTC, trade(), T0 + H4, candle(100, 121, 95, 110))
    assert full.return_pct == pytest.approx(((120 * 0.9995 - 0.005) * 0.999 / (100 * 1.001) - 1) * 100)


# ---- opening hours ------------------------------------------------------------------------
@pytest.mark.parametrize("moment, expected", [
    ("2025-01-03 16:59", True), ("2025-01-03 17:00", False),    # Friday close
    ("2025-01-04 12:00", False), ("2025-01-05 17:59", False),   # weekend
    ("2025-01-05 18:00", True), ("2025-01-07 17:30", False),    # Sunday open, daily break
    ("2025-07-06 18:00", True),                                 # summer time
])
def test_gold_hours(moment, expected):
    assert is_open(GOLD.hours, ts(moment)) is expected
    assert is_open(BTC.hours, ts(moment)) is True


def test_weekend_is_not_open_time_but_costs_nights():
    friday, sunday = ts("2025-01-03 16:00"), ts("2025-01-05 19:00")
    assert open_time(GOLD.hours, friday, sunday) == pd.Timedelta(hours=2)
    assert nights(GOLD.hours, friday, sunday) == 2


def test_weekend_gap_closes_at_the_worse_price():
    closed = check_close(GOLD, trade(GOLD), ts("2025-01-05 18:00"), candle(85, 95, 84, 94))
    assert closed.outcome == "stop" and closed.exit < 85


# ---- backtest and live bot use the same rules ---------------------------------------------
@pytest.mark.parametrize("market", [BTC, GOLD], ids=["btc", "gold"])
def test_live_bot_gives_the_same_trades_as_the_backtest(market):
    candles = waves(market)
    expected = run(candles, market)
    assert len(expected.trades) > 10
    store = MemoryStore()
    store.save_progress(market.id, candles.index[199], 0)
    for end in range(201, len(candles) + 1):    # candle by candle, the newest one still forming
        part = candles.iloc[:end].copy()
        part.iloc[-1, part.columns.get_loc("closed")] = False
        if end % 7 == 0:                        # sometimes the new candle is not there yet
            part = part.iloc[:-1]
        bot.process(market, part, store)
        bot.process(market, part, store)        # twice changes nothing
    bot.process(market, candles, store)
    got = [(t, c) for t, c in store.trades if c]
    assert [(t.entry_time, c.exit_time, c.outcome) for t, c in got] == [(t.entry_time, c.exit_time, c.outcome) for t, c in expected.trades]
    assert [c.return_pct for _, c in got] == pytest.approx([c.return_pct for _, c in expected.trades])


def test_no_look_ahead():
    """Changing future candles must not change earlier trades."""
    candles = waves()
    cut = candles.index[900]
    changed = candles.copy()
    changed.loc[changed.index > cut, ["Open", "High", "Low", "Close"]] *= 3
    before = lambda result: [(t, c) for t, c in result.trades if c.exit_time <= cut]
    assert before(run(candles, BTC)) == before(run(changed, BTC)) != []


def test_only_one_trade_at_a_time():
    trades = run(waves(), BTC).trades
    assert all(b.entry_time > a_close.exit_time for (_, a_close), (b, _) in zip(trades, trades[1:]))


def test_forming_candle_is_ignored():
    candles = waves()
    candles.iloc[-1, candles.columns.get_loc("closed")] = False
    assert run(candles, BTC).equity.index[-1] == candles.index[-2]


def test_report_adds_up():
    data = report(waves(), BTC)
    s = data["summary"]
    assert s["trades"] == s["wins"] + s["losses"] == len(data["trades"])
    assert json.loads(json.dumps(data))["missingCandles"] == 0
    assert drawdown(pd.Series([1.0, 2.0, 1.0, 3.0])) == 50
    assert drawdown(pd.Series([0.9, 0.95])) == pytest.approx(10)


# ---- settings and data --------------------------------------------------------------------
def test_market_with_empty_costs_cannot_be_switched_on():
    with pytest.raises(ValueError, match="spread"):
        parse(GOLD_RAW | {"spread": None})
    assert not load_markets()["xau-usd"].enabled


def test_broken_candles_are_refused():
    good = waves(n=300)
    check_candles(good)
    for bad in (good.iloc[::-1], good.assign(High=1.0), good.assign(Close=np.nan)):
        with pytest.raises(SourceError):
            check_candles(bad)


class Answer:
    def __init__(self, status=200, data=None):
        self.status_code, self._data, self.text = status, data, ""

    def json(self):
        if self._data is None:
            raise ValueError("no json")
        return self._data

    def raise_for_status(self):
        if self.status_code >= 400:
            raise requests.HTTPError(str(self.status_code))


def test_download_is_tried_again(monkeypatch):
    answers = [requests.ConnectionError("down"), Answer(500), Answer(200, [1])]

    def get(*_args, **_kwargs):
        answer = answers.pop(0)
        if isinstance(answer, Exception):
            raise answer
        return answer
    monkeypatch.setattr(adapters.requests, "get", get)
    monkeypatch.setattr(adapters.time, "sleep", lambda _s: None)
    assert get_with_retry("https://example.test", {}) == [1]


# ---- Telegram -----------------------------------------------------------------------------
def test_message_text():
    text = message("open", BTC, trade(BTC), None)
    for part in ("PAPER TRADE", "BTC/USDT", "4H", "Entry: 100.00", "Stop: 90.00", "Target: 120.00", "Reason", "Result"):
        assert part in text
    closed = message("close", BTC, trade(BTC), Close(T0, 90, "stop", -10.2))
    assert "PAPER TRADE" in closed and "-10.20%" in closed
    assert text.endswith("Education only. You can lose money.") and closed.endswith("Education only. You can lose money.")


def fake_telegram(monkeypatch, *answers):
    answers, calls = list(answers), []

    def post(url, **_kwargs):
        calls.append(url)
        answer = answers.pop(0)
        if isinstance(answer, Exception):
            raise answer
        return answer
    monkeypatch.setattr(telegram_module.requests, "post", post)
    return Telegram("SECRET", "-100", wait=lambda _s: None), calls


def test_telegram_tries_again_only_when_safe(monkeypatch):
    busy = Answer(429, {"ok": False, "description": "slow down", "parameters": {"retry_after": 1}})
    client, calls = fake_telegram(monkeypatch, busy, Answer(200, {"ok": True, "result": {}}))
    client.send("hi")
    assert len(calls) == 2

    client, calls = fake_telegram(monkeypatch, requests.ReadTimeout("https://api.telegram.org/botSECRET/ timed out"))
    with pytest.raises(Unknown) as error:
        client.send("hi")
    assert len(calls) == 1 and "SECRET" not in str(error.value)


def test_public_channel_is_refused(monkeypatch):
    client, _ = fake_telegram(monkeypatch, Answer(200, {"ok": True, "result": {"type": "channel", "username": "everyone"}}))
    with pytest.raises(RuntimeError, match="PUBLIC"):
        client.check_private()


def test_find_channel(monkeypatch):
    posts = [{"message": {}}, {"channel_post": {"chat": {"id": -1001, "title": "My test"}}}]
    client, _ = fake_telegram(monkeypatch, Answer(200, {"ok": True, "result": posts}))
    assert client.channels() == {-1001: "My test (private)"}


# ---- database -----------------------------------------------------------------------------
@pytest.fixture
def saved(database):
    """A store in which the bot has seen all the made-up candles."""
    candles, store = waves(), Store()
    with store.market_lock(BTC.id):
        store.start(BTC.id, candles.index[199], float(candles["Close"].iloc[199]))
    bot.process(BTC, candles, store)
    return store


def test_database_gives_the_same_trades(saved):
    expected = run(waves(), BTC)
    got = [(t, c) for t, c in saved.all_trades(BTC.id) if c]
    assert [(t.entry_time, c.outcome) for t, c in got] == [(t.entry_time, c.outcome) for t, c in expected.trades]
    bot.process(BTC, waves(), saved)    # again: nothing new
    assert len([1 for _, c in saved.all_trades(BTC.id) if c]) == len(got)


@pytest.mark.parametrize("sql", [
    "UPDATE learn_results SET return_pct = 99", "DELETE FROM learn_results", "DELETE FROM learn_signals",
    "UPDATE learn_signals SET entry = 1", "TRUNCATE learn_results", "DELETE FROM learn_tracking"])
def test_old_results_cannot_be_changed(saved, sql):
    from db import connect
    with connect() as conn, pytest.raises(psycopg.errors.RaiseException, match="can not be changed"):
        conn.execute(sql)


def test_every_message_is_sent_once_and_in_order(saved):
    sent = []
    failures = iter([Refused("no")])

    def send(text):
        for error in failures:
            raise error
        sent.append(text)
    bot.send_waiting(BTC, saved, send)      # the first message is refused, the others arrive
    bot.send_waiting(BTC, saved, send)      # the refused one is sent now, with its "closed"
    bot.send_waiting(BTC, saved, send)
    trades = saved.all_trades(BTC.id)
    assert len(sent) == len(set(sent)) == len(trades) + sum(c is not None for _, c in trades)


def test_unknown_message_is_never_sent_again(saved):
    count = []

    def send(text):
        count.append(text)
        raise Unknown("timeout")
    bot.send_waiting(BTC, saved, send)
    first = len(count)
    bot.send_waiting(BTC, saved, send)
    assert first == len(count) > 0


def test_first_start_adds_no_old_signals(database):
    store = Store()
    bot.process(BTC, waves(), store)
    assert store.all_trades(BTC.id) == [] and store.progress(BTC.id) == waves().index[-1]


def test_results_api(saved):
    import app
    client = TestClient(app.create_app())
    data = client.get("/api/chart/learn/results?market=btc-usdt").json()
    assert data["summary"]["trades"] == sum("exit" in s for s in data["signals"]) > 10
    assert client.get("/api/chart/learn/results?market=xau-usd").status_code == 400
    assert client.get("/api/chart/learn/results?market=nope").status_code == 400


def test_results_api_before_the_bot_has_started(database):
    import app
    data = TestClient(app.create_app()).get("/api/chart/learn/results?market=btc-usdt").json()
    assert data == {"market": "btc-usdt", "started": None, "signals": []}
