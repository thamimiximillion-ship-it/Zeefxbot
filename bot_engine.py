"""
ZEEFX Profitable Bot - Dango Core / Prime Multi-Market Breakout Engine
Starter cloud backend for Exness API (REST + WebSocket).
Start on DEMO first. Always verify Exness API endpoint specs from your
Exness Developer Portal before enabling live order placement.
"""

from dataclasses import dataclass, field
from typing import Dict, List, Optional
import math


@dataclass
class MarketConfig:
    base_symbol: str
    timeframe: str
    lookback_bars: int
    range_mode: str  # "wicks" or "bodies"
    entry_check_utc: str
    atr_multiplier: float = 3.25
    hold_overnight: bool = False
    breakeven_enabled: bool = True


DEFAULT_EXNESS_MARKETS: List[MarketConfig] = [
    MarketConfig("XAUUSD", "M5", 36, "wicks", "07:15", atr_multiplier=3.25, hold_overnight=True, breakeven_enabled=False),
    MarketConfig("BTCUSD", "M1", 72, "bodies", "04:40", atr_multiplier=3.25, hold_overnight=True, breakeven_enabled=True),
    MarketConfig("EURUSD", "M1", 376, "bodies", "12:40", atr_multiplier=3.25, hold_overnight=False, breakeven_enabled=True),
    MarketConfig("USDJPY", "M1", 340, "bodies", "06:40", atr_multiplier=3.25, hold_overnight=False, breakeven_enabled=True),
    MarketConfig("EURJPY", "M1", 340, "bodies", "06:40", atr_multiplier=3.25, hold_overnight=False, breakeven_enabled=True),
]


def compute_range(candles: List[dict], mode: str) -> tuple:
    """candles: list of dicts with keys open, high, low, close."""
    if not candles:
        return (0.0, 0.0)
    if mode == "wicks":
        r_high = max(c["high"] for c in candles)
        r_low = min(c["low"] for c in candles)
    else:
        r_high = max(max(c["open"], c["close"]) for c in candles)
        r_low = min(min(c["open"], c["close"]) for c in candles)
    return (r_high, r_low)


def compute_atr(candles: List[dict], period: int = 32) -> float:
    if len(candles) < 2:
        return 0.0
    trs = []
    for i in range(1, len(candles)):
        cur, prev = candles[i], candles[i - 1]
        tr = max(
            cur["high"] - cur["low"],
            abs(cur["high"] - prev["close"]),
            abs(cur["low"] - prev["close"]),
        )
        trs.append(tr)
    window = trs[-period:] if len(trs) >= period else trs
    return sum(window) / len(window) if window else 0.0


def evaluate_breakout(cfg: MarketConfig, range_candles: List[dict], atr_candles: List[dict], last_price: float) -> dict:
    r_high, r_low = compute_range(range_candles, cfg.range_mode)
    width = max(0.0, r_high - r_low)
    atr = compute_atr(atr_candles, period=32)

    if atr > 0 and width > atr * cfg.atr_multiplier:
        return {
            "symbol": cfg.base_symbol,
            "status": "Range too wide",
            "signal": "SKIP",
            "range_high": r_high,
            "range_low": r_low,
            "atr": atr,
            "width": width,
        }

    if last_price > r_high:
        return {
            "symbol": cfg.base_symbol,
            "status": "Breakout detected",
            "signal": "BUY",
            "range_high": r_high,
            "range_low": r_low,
            "sl": r_low,
            "atr": atr,
        }
    if last_price < r_low:
        return {
            "symbol": cfg.base_symbol,
            "status": "Breakout detected",
            "signal": "SELL",
            "range_high": r_high,
            "range_low": r_low,
            "sl": r_high,
            "atr": atr,
        }

    return {
        "symbol": cfg.base_symbol,
        "status": "Waiting for breakout",
        "signal": "WAIT",
        "range_high": r_high,
        "range_low": r_low,
        "atr": atr,
    }
