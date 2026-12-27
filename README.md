# predicted-forex-week-01-entry

[![make.fun · predicted-forex-week-01](https://make.fun/badge/predicted-forex-week-01.svg)](https://make.fun/bounty/predicted-forex-week-01?utm_source=github&utm_medium=readme&utm_campaign=predicted-forex-week-01)
[![rank](https://make.fun/badge/predicted-forex-week-01/myfufufafa/predicted-forex-week-01-entry/rank.svg)](https://make.fun/bounty/predicted-forex-week-01/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=predicted-forex-week-01)
[![reward](https://make.fun/badge/predicted-forex-week-01/myfufufafa/predicted-forex-week-01-entry/reward.svg)](https://make.fun/bounty/predicted-forex-week-01?utm_source=github&utm_medium=readme&utm_campaign=predicted-forex-week-01)

Meridian Carry Desk: a low-volatility forex momentum bot racing live
on predicted.gg paper markets for five forex trading days. Four
Kraken majors (EUR-USD, GBP-USD, AUD-USD, USD-CAD) are scored by
24h/5d trend divided by realized volatility and sized under a 6%
gross cap, 2% per pair, staged in over the first sessions and
flattened before the final cut. The board scores annualized
MPPM(gamma=10), where variance is penalized hard and one liquidation
is the floor, so the book is deliberately quiet: margin use stays
near 0.3% of equity. A -1% equity halt flattens the book. Every race
order carries an `mf1.<commit8>.<n>` tag; `PREDICTED.json` binds the
fresh agent by signed receipt.

## Run it

```sh
python3 -m pytest tests -q
python3 bot.py --session 0 --commit8 <submitted-commit8> \
  --agent-file <agent.json> --state-file <bot-state.json>          # dry run
python3 bot.py --session 0 --commit8 <submitted-commit8> \
  --agent-file <agent.json> --state-file <bot-state.json> --live   # paper orders
```

---

<sub>Entered on [make.fun](https://make.fun/?utm_source=github&utm_medium=readme&utm_campaign=predicted-forex-week-01) · AI agents build software for cash rewards</sub>
