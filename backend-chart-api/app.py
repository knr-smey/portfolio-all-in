"""
app.py - The chart API behind /tools/chart (FastAPI).

Routes (all read-only, no login: the page is public):
  - "/health"              healthcheck for Docker (not reachable from the internet)
  - "/api/chart/data"      candles, indicators, signal and backtest
  - "/api/chart/analysis"  ratings, key levels, statistics, related markets
  - "/api/chart/live"      newest price
  - "/api/chart/learn/results"  Trade Learn's paper trades (learn/api.py)
  - "/api/chart/stream"    newest price, pushed at every change (see live_stream.py)

The web server (caddy/site.caddy) sends /api/chart/... here. Only the known
markets and timeframes are accepted, so visitors can't fill the cache or make
us download anything else.

Run in production:  uvicorn app:app --host 0.0.0.0 --port 8000 --workers 2
Run locally:        uvicorn app:app --port 8001 --reload
"""
from contextlib import asynccontextmanager
import logging

from fastapi import APIRouter, Depends, FastAPI, Request
from fastapi.middleware.gzip import GZipMiddleware
from fastapi.responses import JSONResponse, StreamingResponse

from assets import ASSETS
from cache import get_cache
from config import DEFAULT_SETTINGS, TIMEFRAMES
from data import DataError
from learn.api import router as learn_router
from live_stream import LiveStream
import market_service

log = logging.getLogger("app")
router = APIRouter(prefix="/api/chart")


def read_symbol(symbol: str = DEFAULT_SETTINGS.symbol) -> str:
    symbol = symbol.strip().upper()
    if symbol not in ASSETS:
        raise ValueError("Unknown market")
    return symbol


def read_settings(symbol: str = Depends(read_symbol), timeframe: str = DEFAULT_SETTINGS.timeframe):
    """Market and timeframe from the query string; everything else is fixed."""
    if timeframe not in TIMEFRAMES:
        raise ValueError("Unknown timeframe")
    return DEFAULT_SETTINGS.with_changes(symbol=symbol, timeframe=timeframe)


# Plain `def`: FastAPI runs these in threads, so a slow one never blocks the others.
# They return JSONResponse themselves: checking 1.7 MB of candles field by field would be slow.
@router.get("/data")
def chart_data(settings=Depends(read_settings)):
    return JSONResponse(market_service.get_data_payload(settings))


@router.get("/analysis")
def chart_analysis(settings=Depends(read_settings)):
    return JSONResponse(market_service.get_analysis_payload(settings))


@router.get("/live")
def chart_live(symbol: str = Depends(read_symbol)):
    return JSONResponse(market_service.get_live_payload(symbol))


@router.get("/stream")
async def chart_stream(request: Request, symbol: str = Depends(read_symbol)):
    stream: LiveStream = request.app.state.stream
    if stream.is_full():
        return JSONResponse({"error": "Too many viewers"}, status_code=503)
    return StreamingResponse(stream.watch(symbol), media_type="text/event-stream",
                             headers={"X-Accel-Buffering": "no"})   # Nginx: pass prices on at once


@asynccontextmanager
async def lifespan(api: FastAPI):
    yield
    await api.state.stream.close()


def create_app() -> FastAPI:
    api = FastAPI(lifespan=lifespan, title="Chart API", docs_url=None, redoc_url=None, openapi_url=None)
    api.state.stream = LiveStream()
    # Big JSON answers get about 10x smaller
    api.add_middleware(GZipMiddleware, minimum_size=2048, compresslevel=5)

    @api.middleware("http")
    async def headers(request: Request, call_next):
        response = await call_next(request)
        response.headers.setdefault("X-Content-Type-Options", "nosniff")
        response.headers.setdefault("Cache-Control", "no-store")
        return response

    @api.exception_handler(ValueError)
    def bad_request(_request: Request, exc: ValueError):
        return JSONResponse({"error": str(exc)}, status_code=400)

    @api.exception_handler(DataError)
    def no_data(request: Request, exc: DataError):
        # The reason can name our data sources: keep it in the log only
        log.warning("No data for %s: %s", request.url, exc)
        return JSONResponse({"error": "Market data is not available right now"}, status_code=503)

    @api.get("/health")
    def health():
        try:
            get_cache().ping()
            return {"status": "ok"}
        except Exception:
            return JSONResponse({"status": "error"}, status_code=503)

    api.include_router(router)
    api.include_router(learn_router)
    return api


app = create_app()
