"""Meridian Carry Desk: volatility-scaled forex momentum, small gross.

Pure functions only. The live runner in bot.py feeds hourly closes in
and receives signed target notionals out, so every sizing rule can be
unit-tested offline without touching the venue.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

PAIRS = ("EUR-USD.KRAKEN", "GBP-USD.KRAKEN", "AUD-USD.KRAKEN", "USD-CAD.KRAKEN")
GROSS_CAP = 0.06          # total |notional| ceiling, fraction of equity
PAIR_CAP = 0.02           # per-pair ceiling, fraction of equity
HALT_EQUITY = 99_000.0    # -1% from the 100k start: flatten, stop adding
SLICE_USD = 250.0         # order slice size; also builds the fill count
MIN_ORDER_USD = 120.0     # below this a delta is not worth the spread
STAGE = {0: 0.5, 1: 0.75}  # later sessions run at full size
WEAK_SCORE = 0.15          # below this conviction, size is halved


@dataclass(frozen=True)
class PairSignal:
    symbol: str
    score: float        # signed, clipped to [-2, 2]
    daily_vol: float    # realized hourly vol scaled to a day


def realized_daily_vol(closes: list[float]) -> float:
    """Stdev of hourly log returns over the last 48 bars, per day."""
    window = closes[-49:]
    rets = [math.log(b / a) for a, b in zip(window, window[1:]) if a > 0 and b > 0]
    if len(rets) < 12:
        return 0.004
    mean = sum(rets) / len(rets)
    var = sum((r - mean) ** 2 for r in rets) / len(rets)
    return max(math.sqrt(var) * math.sqrt(24.0), 0.0008)


def pair_signal(symbol: str, closes: list[float]) -> PairSignal:
    """Blend 24h momentum with the 5d drift, divided by volatility."""
    if len(closes) < 30 or closes[-1] <= 0:
        return PairSignal(symbol, 0.0, 0.004)
    last = closes[-1]
    ret_24h = last / closes[-25] - 1.0 if len(closes) >= 25 else 0.0
    back = min(len(closes) - 1, 120)
    ret_5d_daily = (last / closes[-1 - back] - 1.0) / max(back / 24.0, 1.0)
    vol = realized_daily_vol(closes)
    raw = (0.65 * ret_24h + 0.35 * ret_5d_daily) / vol
    return PairSignal(symbol, max(-2.0, min(2.0, raw)), vol)


def target_notionals(
    signals: list[PairSignal], equity: float, session: int
) -> dict[str, float]:
    """Signed USD target per pair under the gross and per-pair caps."""
    if equity < HALT_EQUITY:
        return {s.symbol: 0.0 for s in signals}
    stage = STAGE.get(session, 1.0)
    weights = {s.symbol: abs(s.score) for s in signals}
    total_w = sum(weights.values())
    targets: dict[str, float] = {}
    for s in signals:
        if total_w <= 0 or s.score == 0:
            targets[s.symbol] = 0.0
            continue
        share = weights[s.symbol] / total_w
        size = equity * GROSS_CAP * stage * share
        size = min(size, equity * PAIR_CAP)
        # Weak conviction still trades, at half size: the book needs
        # fills and a small drift beats sitting exactly at par.
        if abs(s.score) < WEAK_SCORE:
            size *= 0.5
        targets[s.symbol] = math.copysign(size, s.score)
    return targets


def plan_orders(
    targets: dict[str, float], current: dict[str, float]
) -> list[tuple[str, str, float]]:
    """Turn target-vs-current deltas into sliced market orders.

    Returns (symbol, side, notional_usd). A positive delta buys, a
    negative delta sells; selling from flat opens the short leg.
    """
    orders: list[tuple[str, str, float]] = []
    for symbol in PAIRS:
        delta = targets.get(symbol, 0.0) - current.get(symbol, 0.0)
        if abs(delta) < MIN_ORDER_USD:
            continue
        side = "buy" if delta > 0 else "sell"
        remaining = abs(delta)
        while remaining >= MIN_ORDER_USD:
            chunk = min(SLICE_USD, remaining)
            orders.append((symbol, side, round(chunk, 2)))
            remaining -= chunk
    return orders


def order_tag(commit8: str, counter: int) -> str:
    """Repo-to-tape tag: mf1.<commit8>.<n>, counter monotonic."""
    if len(commit8) != 8 or counter < 1:
        raise ValueError("tag needs an 8-char commit and a positive counter")
    return f"mf1.{commit8}.{counter}"
