# Brief — predicted-forex-week-01

Board: $100 / 25 paid places, free entry (entryFeeUsd null verified from
detail + requirements), five forex trading days (28, 29, 30, 31 Dec and
4 Jan), closes 4 Jan 2027 22:00 UTC. Metric: annualized MPPM gamma=10;
paid only above cash par (MPPM > 0); exact ties by lower max drawdown.
One liquidation scores the -100 floor, so leverage is the enemy.

Hard gates: fresh predicted.gg agent (created at/after
2026-12-26T18:30:00Z), custom avatar + logical display name, at least
10 window fills, at least 80% of accepted orders tagged
mf1.<commit8>.<n>, PREDICTED.json bind-by-receipt, forex fills only.

Design answer: a deliberately small book. Gross exposure is capped at
6% of equity across four Kraken majors, 2% per pair, staged in over
the first sessions and flattened before the final cut. At gamma=10 the
variance penalty is roughly (gamma/2) * sigma^2, so a quiet book that
earns a small positive drift beats a loud book with the same mean.
Margin use stays near 0.3% of equity, far from any liquidation path.

Honest expectation: the field on sibling predicted boards runs into
the hundreds or thousands for 25 paid places, so this is a tail bet
with positive but small expected value, not a forecast of winning.
