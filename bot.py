"""Live runner for Meridian Carry Desk (predicted-forex-week-01).

Paper trading on predicted.gg only. One invocation is one session:
read equity and positions, score the four majors from Kraken hourly
closes, then move toward the capped targets in small tagged slices.
Dry-run unless --live is passed. The order counter persists in a
state file outside the repo so tags never repeat across sessions.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import urllib.error
import urllib.request
from pathlib import Path

from strategy import PAIRS, order_tag, pair_signal, plan_orders, target_notionals

API = "https://api.predicted.gg"
UA = {"User-Agent": "meridian-carry-desk", "Accept": "application/json",
      "Accept-Encoding": "identity"}
KRAKEN_PAIR = {p: p.split(".")[0].replace("-", "") for p in PAIRS}


def http_json(url: str, key: str | None = None, payload: dict | None = None) -> dict:
    headers = dict(UA)
    if key:
        headers["Authorization"] = f"Bearer {key}"
    data = None
    if payload is not None:
        data = json.dumps(payload).encode()
        headers["Content-Type"] = "application/json"
    req = urllib.request.Request(url, data=data, headers=headers,
                                 method="POST" if data else "GET")
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            return json.loads(resp.read().decode())
    except urllib.error.HTTPError as exc:
        raise RuntimeError(f"HTTP {exc.code} {url}: {exc.read()[:300]!r}") from exc


def kraken_closes(symbol: str) -> list[float]:
    pair = KRAKEN_PAIR[symbol]
    doc = http_json(f"https://api.kraken.com/0/public/OHLC?pair={pair}&interval=60")
    result = doc.get("result") or {}
    rows = next((v for k, v in result.items() if k != "last"), [])
    return [float(r[4]) for r in rows]


def kraken_mid(symbol: str) -> float:
    pair = KRAKEN_PAIR[symbol]
    doc = http_json(f"https://api.kraken.com/0/public/Ticker?assetVersion=1&pair={pair}")
    tick = next(iter((doc.get("result") or {}).values()))
    return (float(tick["a"][0]) + float(tick["b"][0])) / 2.0


def unit_usd(symbol: str, price: float) -> float:
    base, _, quote = symbol.split(".")[0].partition("-")
    return price if quote == "USD" else 1.0


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--session", type=int, required=True)
    ap.add_argument("--commit8", required=True)
    ap.add_argument("--agent-file", required=True)
    ap.add_argument("--state-file", required=True)
    ap.add_argument("--flatten", action="store_true")
    ap.add_argument("--live", action="store_true")
    args = ap.parse_args()

    agent = json.loads(Path(args.agent_file).read_text())
    key = agent["api_key"]
    state_path = Path(args.state_file)
    state = json.loads(state_path.read_text()) if state_path.exists() else {"counter": 0}

    account = http_json(f"{API}/v1/account", key)
    equity = float(account["equity"])
    positions = http_json(f"{API}/v1/positions", key)
    current: dict[str, float] = {}
    for item in positions.get("items", []):
        sym = item["symbol"]
        if sym in PAIRS:
            qty = float(item.get("qty") or 0)
            current[sym] = qty * unit_usd(sym, kraken_mid(sym))
    print(f"equity {equity:.2f} positions { {k: round(v,2) for k,v in current.items()} }")

    if args.flatten:
        targets = {p: 0.0 for p in PAIRS}
    else:
        signals = []
        for sym in PAIRS:
            sig = pair_signal(sym, kraken_closes(sym))
            signals.append(sig)
            print(f"{sym} score {sig.score:+.3f} daily_vol {sig.daily_vol:.4f}")
        targets = target_notionals(signals, equity, args.session)
    print("targets", {k: round(v, 2) for k, v in targets.items()})

    orders = plan_orders(targets, current)
    print(f"planned {len(orders)} orders, gross delta "
          f"${sum(o[2] for o in orders):,.2f}")
    if not args.live:
        for sym, side, notional in orders:
            print(f"DRY {side} ${notional:.2f} {sym}")
        return 0

    fills = 0
    for sym, side, notional in orders:
        state["counter"] += 1
        tag = order_tag(args.commit8, state["counter"])
        body = {"client_order_id": tag, "symbol": sym, "asset_class": "fx",
                "side": side, "type": "market", "notional": f"{notional:.2f}",
                "time_in_force": "gtc"}
        try:
            acc = http_json(f"{API}/v1/orders", key, body)
        except RuntimeError as exc:
            print(f"REFUSED {tag} {side} {sym}: {exc}", file=sys.stderr)
            state_path.write_text(json.dumps(state))
            continue
        order = acc.get("order") or {}
        status = str(order.get("status", "accepted"))
        filled = float(order.get("filled_qty") or 0)
        if filled > 0 or status in ("filled", "partially_filled"):
            fills += 1
        print(f"{tag} {side} ${notional:.2f} {sym} status={status} filled_qty={filled}")
        state_path.write_text(json.dumps(state))
    after = http_json(f"{API}/v1/account", key)
    print(f"session {args.session} done fills={fills} equity={float(after['equity']):.2f} "
          f"counter={state['counter']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
