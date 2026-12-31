"""api.py - /api/chart/learn/results: the live paper trades for the website's Results page (read-only)."""
import pandas as pd
from fastapi import APIRouter
from fastapi.responses import JSONResponse

from learn.backtest import drawdown
from learn.engine import buy_price, net_return, sell_price
from learn.hours import nights
from learn.markets import enabled_markets
from learn.store import Store

router = APIRouter(prefix="/api/chart/learn")


@router.get("/results")
def results(market: str):
    chosen = next((m for m in enabled_markets() if m.id == market), None)
    if chosen is None:
        raise ValueError("Unknown market")
    store = Store()
    tracking = store.tracking(chosen.id)
    if tracking is None:
        return JSONResponse({"market": chosen.id, "started": None, "signals": []})

    trades = store.all_trades(chosen.id)
    done = [closed for _, closed in trades if closed]
    balance = pd.Series([1.0] + [1 + c.return_pct / 100 for c in done]).cumprod()
    wins = sum(c.return_pct > 0 for c in done)
    held = nights(chosen.hours, tracking["started"], tracking["updated"])
    hold = net_return(chosen, buy_price(chosen, tracking["start_price"]), sell_price(chosen, tracking["price"]), held)
    d = chosen.decimals
    return JSONResponse({
        "market": chosen.id,
        "started": tracking["started"].isoformat(),
        "updated": tracking["updated"].isoformat(),
        "summary": {
            "trades": len(done), "wins": wins, "losses": len(done) - wins,
            "winRate": round(100 * wins / len(done), 1) if done else None,
            "returnPct": round((balance.iloc[-1] - 1) * 100, 1),
            "drawdownPct": round(drawdown(balance), 1),     # counted from closed trades
            "holdReturnPct": round(hold * 100, 1),
        },
        "signals": [{
            "signalTime": t.signal_time.isoformat(), "entryTime": t.entry_time.isoformat(),
            "entry": round(t.entry, d), "stop": round(t.stop, d), "target": round(t.target, d),
            **({"exitTime": c.exit_time.isoformat(), "exit": round(c.exit, d), "outcome": c.outcome,
                "returnPct": round(c.return_pct, 2)} if c else {}),
        } for t, c in trades],
    })
