"""Tests for the Telegram signal bots: daily limit, separate markets, results, no duplicates."""
from types import SimpleNamespace

import pandas as pd
import pytest

import alert_bot
import bot_store
import config
from bot_store import Bot
from db import connect
import secret_box
from learn.telegram import Refused, Telegram, Unknown

NOW = pd.Timestamp.now(tz="UTC").floor("h") + pd.Timedelta(minutes=5)
CANDLE = NOW.floor("h") - pd.Timedelta(hours=1)      # closed 5 minutes ago
KEY = "only-for-tests-0123456789-abcdefghij"      # the same as in Laravel's phpunit.xml
BOT = Bot("BTCUSD", True, "123:secret", "-100", "", "1h", "en", 3, True, False)


@pytest.fixture
def bots(database, monkeypatch):
    table = f"{database}.signal_bots"
    monkeypatch.setattr(bot_store, "BOTS_TABLE", table)
    monkeypatch.setattr(config, "BOT_KEY", KEY)
    with connect() as conn:       # the same columns as Laravel's migration
        conn.execute(f"""CREATE TABLE {table} (market TEXT PRIMARY KEY, enabled BOOLEAN DEFAULT false, token TEXT,
            chat_id TEXT, topic_id TEXT, strategy TEXT DEFAULT 'ema',
            account_balance NUMERIC(14,2) DEFAULT 10000, risk_percent NUMERIC(5,2) DEFAULT 1, timeframe TEXT DEFAULT '1h', language TEXT DEFAULT 'km', daily_limit SMALLINT DEFAULT 3,
            send_exits BOOLEAN DEFAULT true, send_status BOOLEAN DEFAULT false, updated_at TIMESTAMPTZ,
            last_checked_at TIMESTAMPTZ, sent_today SMALLINT DEFAULT 0, last_error TEXT)""")
        conn.execute(f"INSERT INTO {table} (market) VALUES ('BTCUSD'), ('XAUUSD')")
    return table


@pytest.fixture
def telegram(monkeypatch):
    """Collects the messages instead of sending them. Put an exception in `fail` to break it."""
    box = SimpleNamespace(sent=[], fail=None)

    class Fake:
        def __init__(self, token, chat_id, topic_id):
            self.chat = chat_id

        def send(self, text):
            if box.fail:
                raise box.fail
            box.sent.append((self.chat, text))

    monkeypatch.setattr(alert_bot, "Telegram", Fake)
    return box


@pytest.fixture
def market(monkeypatch):
    """What the strategy says. signal(time) opens a trade on that candle, close(time) ends it."""
    state = SimpleNamespace(open=None, trades=[], candle=CANDLE)

    def signal(time):
        state.candle = time
        state.open = {"time": time, "side": 1, "entry": 100.0, "sl": 90.0, "tp": 120.0, "lots": 0.1}

    def close(time):
        state.trades.append({"date": state.open["time"], "side": "BUY", "entry": 100.0, "exit": 120.0,
                             "exit_date": time, "reason": "TP", "result_r": 2.0})
        state.candle, state.open = time, None

    def evaluate(symbol, timeframe):
        candle = pd.Series({"trend": "UP", "rsi": 55.0, "atr": 5.0, "Close": 100.0, "ema_fast": 2.0,
                            "ema_slow": 1.0}, name=state.candle)
        result = SimpleNamespace(open_trade=state.open,
                                 trades=pd.DataFrame(state.trades, columns=["date", "side", "entry", "exit",
                                                                            "exit_date", "reason", "result_r"]))
        return config.DEFAULT_SETTINGS.with_changes(symbol=symbol, timeframe=timeframe), result, candle, None

    monkeypatch.setattr(alert_bot, "evaluate", evaluate)
    state.signal, state.close = signal, close
    return state


def test_a_signal_is_sent_once(bots, telegram, market):
    market.signal(CANDLE)
    alert_bot.check_bot(BOT, NOW)
    alert_bot.check_bot(BOT, NOW)
    assert len(telegram.sent) == 1 and "BUY BTC" in telegram.sent[0][1]


@pytest.mark.parametrize("limit", [1, 3, 5])
def test_daily_limit(bots, telegram, market, limit):
    bot = Bot(**{**BOT.__dict__, "daily_limit": limit})
    for i in range(7):
        market.signal(CANDLE - pd.Timedelta(minutes=i))
        alert_bot.check_bot(bot, NOW)
    assert len(telegram.sent) == limit
    # Tomorrow it may send again
    with connect() as conn:
        conn.execute("UPDATE bot_signals SET sent_at = sent_at - interval '1 day'")
    market.signal(CANDLE)
    with connect() as conn:
        conn.execute("DELETE FROM bot_signals WHERE entry_time = %s", (CANDLE.to_pydatetime(),))
    alert_bot.check_bot(bot, NOW)
    assert len(telegram.sent) == limit + 1


def test_gold_and_bitcoin_have_their_own_limit_and_chat(bots, telegram, market):
    gold = Bot(**{**BOT.__dict__, "market": "XAUUSD", "chat_id": "-200", "daily_limit": 1})
    bitcoin = Bot(**{**BOT.__dict__, "daily_limit": 1})
    market.signal(CANDLE)
    for bot in (gold, bitcoin):
        alert_bot.check_bot(bot, NOW)
    assert [(chat, "GOLD" in text) for chat, text in telegram.sent] == [("-200", True), ("-100", False)]


@pytest.mark.parametrize("topic", ["42", None])
def test_topic_is_optional(bots, market, monkeypatch, topic):
    with connect() as conn:
        conn.execute(f"UPDATE {bots} SET enabled = true, token = %s, chat_id = %s, topic_id = %s WHERE market = 'BTCUSD'",
                     (secret_box.lock("t", "BTCUSD", "token"), secret_box.lock("-100", "BTCUSD", "chat_id"), topic))
    calls = []
    monkeypatch.setattr(Telegram, "_call", lambda self, method, data: calls.append(data) or {})
    market.signal(CANDLE)
    alert_bot.check_bot(bot_store.load_bots()[0], NOW)
    assert len(calls) == 1 and calls[0].get("message_thread_id") == topic


def test_result_is_sent_for_sent_signals_only_and_does_not_count(bots, telegram, market):
    bot = Bot(**{**BOT.__dict__, "daily_limit": 1})
    market.signal(CANDLE - pd.Timedelta(minutes=2))
    alert_bot.check_bot(bot, NOW)
    market.close(CANDLE - pd.Timedelta(minutes=1))
    alert_bot.check_bot(bot, NOW)
    alert_bot.check_bot(bot, NOW)
    assert len(telegram.sent) == 2 and "TP HIT" in telegram.sent[1][1]
    # Over the limit: neither the signal nor its result
    market.signal(CANDLE)
    alert_bot.check_bot(bot, NOW)
    market.close(CANDLE)
    alert_bot.check_bot(bot, NOW)
    assert len(telegram.sent) == 2


def test_results_can_be_turned_off(bots, telegram, market):
    bot = Bot(**{**BOT.__dict__, "send_exits": False})
    market.signal(CANDLE)
    alert_bot.check_bot(bot, NOW)
    market.close(CANDLE)
    alert_bot.check_bot(bot, NOW)
    assert len(telegram.sent) == 1 and bot_store.open_signals("BTCUSD") == []


def test_old_signals_are_not_sent(bots, telegram, market):
    market.signal(CANDLE)
    alert_bot.check_bot(BOT, NOW + pd.Timedelta(hours=1))      # e.g. gold on a weekend
    assert telegram.sent == []


def test_refused_is_tried_again_but_unknown_is_not(bots, telegram, market):
    market.signal(CANDLE)
    telegram.fail = Refused("chat not found")
    with pytest.raises(Refused):
        alert_bot.check_bot(BOT, NOW)
    assert bot_store.sent_today("BTCUSD") == 0
    telegram.fail = Unknown("connection broke")
    alert_bot.check_bot(BOT, NOW)
    telegram.fail = None
    alert_bot.check_bot(BOT, NOW)
    assert telegram.sent == [] and bot_store.sent_today("BTCUSD") == 1


def test_one_broken_bot_does_not_stop_the_other(bots, telegram, market, monkeypatch):
    with connect() as conn:
        for name in ("BTCUSD", "XAUUSD"):
            conn.execute(f"UPDATE {bots} SET enabled = true, token = %s, chat_id = %s WHERE market = %s",
                         (secret_box.lock("t", name, "token"), secret_box.lock(name, name, "chat_id"), name))
    checked = []

    def check(bot):
        checked.append(bot.market)
        if bot.market == "BTCUSD":
            raise Refused("Telegram error 400: chat not found")

    monkeypatch.setattr(alert_bot, "check_bot", check)
    alert_bot.check_all()
    assert checked == ["BTCUSD", "XAUUSD"]
    with connect() as conn:
        rows = conn.execute(f"SELECT last_error, last_checked_at IS NOT NULL FROM {bots} ORDER BY market").fetchall()
    assert rows == [("Telegram error 400: chat not found", True), (None, True)]


def test_switched_off_bots_send_nothing(bots, telegram, market):
    market.signal(CANDLE)
    alert_bot.check_all()
    assert telegram.sent == []


def test_secrets_only_open_with_the_right_key_in_the_right_place(bots, telegram, market, monkeypatch):
    stored = secret_box.lock("123:abc", "BTCUSD", "token")
    assert "123:abc" not in stored and stored != secret_box.lock("123:abc", "BTCUSD", "token")
    assert secret_box.unlock(stored, "BTCUSD", "token") == "123:abc"
    with pytest.raises(secret_box.CannotOpen):
        secret_box.unlock(stored, "XAUUSD", "token")
    with connect() as conn:
        conn.execute(f"UPDATE {bots} SET enabled = true, token = %s, chat_id = %s WHERE market = 'BTCUSD'",
                     (stored, secret_box.lock("-100", "BTCUSD", "chat_id")))
    market.signal(CANDLE)
    for wrong in ("another-key-" * 4, ""):
        monkeypatch.setattr(config, "BOT_KEY", wrong)
        alert_bot.check_all()
        with connect() as conn:
            error = conn.execute(f"SELECT last_error FROM {bots} WHERE market = 'BTCUSD'").fetchone()[0]
        assert telegram.sent == [] and "Can't open" in error


def test_opens_a_known_value(monkeypatch):
    monkeypatch.setattr(config, "BOT_KEY", KEY)     # Laravel's SignalBotTest opens the same text
    assert secret_box.unlock("v1.sqmSejWGTIE9nafRZvVp3EI5Jd7+6qAEWrtB/CTxRzuYSWC5JVr8gSKsLrB4JgemcmNIKJmI", "XAUUSD", "token") == "123:python"


@pytest.mark.parametrize("timeframe", ["1m", "2m", "3m", "1h"])
def test_env_bot_is_copied_once(bots, monkeypatch, timeframe):
    monkeypatch.setattr(config, "ALERT_TIMEFRAME", timeframe)
    monkeypatch.setattr(config, "TELEGRAM_TOKEN", "123:abc")
    monkeypatch.setattr(config, "TELEGRAM_CHAT_ID", "42")
    assert bot_store.import_env_bot()
    assert not bot_store.import_env_bot()       # the dashboard's settings are never overwritten
    bitcoin, gold = bot_store.load_bots()
    assert bitcoin.timeframe == timeframe
    assert bitcoin.enabled and bitcoin.chat_id == "42" and not gold.enabled
    assert "123:abc" not in repr(bitcoin)
    with connect() as conn:
        assert "123:abc" not in conn.execute(f"SELECT token FROM {bots} WHERE market = 'BTCUSD'").fetchone()[0]


@pytest.mark.parametrize("strategy,count", [("ema", 1), ("fvg", 1), ("both", 2)])
def test_fvg_and_ema_same_candle(bots, telegram, market, monkeypatch, strategy, count):
    from dataclasses import replace
    import fvg_alerts

    market.signal(CANDLE)
    stamp = int(CANDLE.timestamp())
    plan = dict(time=stamp, entry=100., stop=90., target=120., side="BUY")
    state = dict(asOf=stamp, events=[], gap=None, plan=plan)
    bars = [dict(time=stamp, low=50, high=150)]
    monkeypatch.setattr(fvg_alerts, "scan", lambda frame: (bars, state))
    bot = replace(BOT, strategy=strategy)
    for _ in range(2):
        alert_bot.check_bot(bot, NOW)
    assert len(telegram.sent) == bot_store.sent_today(bot.market) == count
    if strategy == "ema":
        assert "FVG" not in telegram.sent[0][1]
        return
    text = telegram.sent[-1][1]
    assert "FVG BUY" in text and "TP1 (guide): 110.00" in text and "TP2 (guide): 115.00" in text
    assert "SL: 90.00" in text and "Final TP: 120.00" in text
    bars.append(dict(time=stamp + 3600, low=95, high=116))
    state.update(asOf=stamp+3600, plan=None)
    for _ in range(2):
        alert_bot.check_bot(bot, NOW)
    assert len(telegram.sent) == count + 2
    assert "TP1 reached" in telegram.sent[-2][1] and "TP2 reached" in telegram.sent[-1][1]
    bars.append(dict(time=stamp + 7200, low=101, high=122))
    alert_bot.check_bot(bot, NOW)
    assert "Final TP reached" in telegram.sent[-1][1]
    assert not bot_store.pending_fvg(bot.market)


def test_fvg_setup_limit_and_retry(bots, telegram, market, monkeypatch):
    from dataclasses import replace
    import fvg_alerts

    stamp = int(CANDLE.timestamp())
    gap = dict(time=stamp-7200, up=False, low=100, high=110)
    state = dict(asOf=stamp, events=[], gap=gap, plan=None)
    monkeypatch.setattr(fvg_alerts, "scan", lambda frame: ([dict(time=stamp)], state))
    bot = replace(BOT, strategy="fvg", send_status=True, daily_limit=1, language="km")
    for _ in range(2):
        alert_bot.check_bot(bot, NOW)
    assert len(telegram.sent) == 1 and "រង់ចាំ" in telegram.sent[0][1]
    assert bot_store.sent_today(bot.market) == 0
    state["plan"] = dict(time=stamp, entry=99., stop=110., target=77., side="SELL")
    alert_bot.check_bot(bot, NOW + pd.Timedelta(hours=2))
    assert len(telegram.sent) == 1
    telegram.fail = Refused("test")
    with pytest.raises(Refused):
        alert_bot.check_bot(bot, NOW)
    assert not bot_store.pending_fvg(bot.market)
    telegram.fail = None
    alert_bot.check_bot(bot, NOW)
    assert "FVG SELL" in telegram.sent[-1][1] and "តម្លៃចូល" in telegram.sent[-1][1]
    market.signal(CANDLE)
    alert_bot.check_bot(replace(bot, strategy="both"), NOW)
    assert bot_store.sent_today(bot.market) == 1 and len(telegram.sent) == 2


def test_fvg_candle_replay():
    import fvg_alerts

    prices = [100, 103, 106, 104, 102, 103, 110, 112, 109]
    frame = pd.DataFrame(dict(Open=[100, 100, 103, 106, 104, 102, 103, 110, 112],
                              High=[p+1 for p in prices], Low=[p-1 for p in prices],
                              Close=prices, closed=True),
                         index=pd.date_range("2026-01-01", periods=len(prices), freq="h", tz="UTC"))
    frame.loc[frame.index[-1], "closed"] = False
    bars, state = fvg_alerts.scan(frame)
    assert len(bars) == 8 and state["asOf"] == int(frame.index[-2].timestamp())
    assert state["gap"] and not state["plan"]
    bars = [dict(time=1), dict(time=2, high=115, low=75)]
    assert list(fvg_alerts.milestones(bars, {"events": []}, 1, 100., 110., 80., 0)) == [(3, "SL", 110., 2)]
