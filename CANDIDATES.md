# Candidates considered

1. **Volatility-scaled momentum, small gross (chosen).** Rank four
   majors by 24h and 5d trend divided by realized volatility, size by
   conviction under a 6% gross cap. Fits gamma=10: return per unit of
   variance is what is scored.
2. Carry basket (long high-yielders, short funders). Rejected as the
   primary signal: overnight financing on predicted.gg is not quoted
   in advance, and a week is too short for carry to dominate spread
   and swap uncertainty. Kept only as a tiebreak flavour in sizing.
3. Mean reversion on hourly z-scores. Rejected: needs many round
   trips, each paying spread, and five daily splits reward drift
   more than intraday noise harvesting.
4. Single-pair concentrated trend. Rejected: one pair at size raises
   variance without raising expected drift; drawdown tie-break also
   punishes it.
5. Flat except minimum fills. Rejected: MPPM of a flat book is at or
   below par after fees, and paid places require beating par.

Duel outcome: candidate 1 wins on variance efficiency and gate
safety; candidate 5 is the fallback if equity drawdown hits the halt.
