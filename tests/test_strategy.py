import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from strategy import (PAIRS, PairSignal, order_tag, pair_signal,
                      plan_orders, realized_daily_vol, target_notionals)


def rising(n=200, step=0.0004):
    return [1.10 * (1 + step) ** i for i in range(n)]


def test_uptrend_scores_positive():
    assert pair_signal(PAIRS[0], rising()).score > 0.5


def test_downtrend_scores_negative():
    assert pair_signal(PAIRS[0], rising(step=-0.0004)).score < -0.5


def test_short_history_is_flat():
    assert pair_signal(PAIRS[0], [1.1, 1.2]).score == 0.0


def test_vol_floor():
    assert realized_daily_vol([1.0] * 60) >= 0.0008


def test_gross_and_pair_caps():
    sigs = [PairSignal(p, 2.0, 0.004) for p in PAIRS]
    targets = target_notionals(sigs, 100_000.0, session=2)
    assert sum(abs(v) for v in targets.values()) <= 6_000.0 + 1e-6
    assert all(abs(v) <= 2_000.0 + 1e-6 for v in targets.values())


def test_staging_halves_first_session():
    sigs = [PairSignal(p, 2.0, 0.004) for p in PAIRS]
    first = sum(abs(v) for v in target_notionals(sigs, 100_000.0, 0).values())
    later = sum(abs(v) for v in target_notionals(sigs, 100_000.0, 2).values())
    assert math.isclose(first, later / 2, rel_tol=0.01)


def test_halt_flattens():
    sigs = [PairSignal(p, 2.0, 0.004) for p in PAIRS]
    assert all(v == 0 for v in target_notionals(sigs, 98_500.0, 2).values())


def test_plan_slices_and_sides():
    targets = {PAIRS[0]: 1_000.0, PAIRS[1]: -900.0}
    orders = plan_orders(targets, {})
    assert [o[1] for o in orders if o[0] == PAIRS[0]] == ["buy"] * 4
    assert [o[1] for o in orders if o[0] == PAIRS[1]] == ["sell"] * 4
    assert all(o[2] <= 250.0 for o in orders)


def test_plan_skips_dust_delta():
    assert plan_orders({PAIRS[0]: 50.0}, {}) == []


def test_tag_format():
    assert order_tag("abcd1234", 7) == "mf1.abcd1234.7"
