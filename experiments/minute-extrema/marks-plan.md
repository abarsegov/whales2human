# Can the depths listed with B's clicks constrain the order?

FL303 · 31 December 2026 UTC · @abarsegov with OpenAI Codex.

Follow FL301 and FL302, after reading the #5443 results at
9e3128211. The single shared sw05_199c segment starting at
zero-based minute 304 contributes 94.808 m twice. Its tag has
median absolute discrepancy 10.616 m at close timestamps
[#3146](https://github.com/DenisSergeevitch/whales2human/pull/3146)
as reported in [#5443](https://github.com/DenisSergeevitch/whales2human/pull/5443).
Can the marks themselves corroborate a turn? Can they constrain
the two alternative paths per minute? This is a conditional
measurement audit on reused tags, with no new predictor or fit.

## Frozen data and checks

Use FL301 pins, clocks and 30 matches unchanged. Verify the 179
unique B minutes from the current and next periods, including
cancellations, and 158 before the first flag. Read all available
S429C B depth marks in each half-open minute on its printed
clock, including rapid runs. No use as predictors or for picking
pairs. Verify times against FL301. Report missing, duplicate
and inconsistent observations. Give duplicate times one latent
depth, retaining both outer observations. Count empty minutes.
For path tests treat every depth as inside the first and last
samples of its assigned minute. This is an approximation.
Repeat with the outer two seconds removed from each minute.
Do not tune any offsets. A failure can reflect incompatible
clocks, interpolation, different filters or sampling conventions.

## Two checks

1. For 199c rows 304 through 306 inclusive, count marks and
report their coverage. Compute the largest ordered increase and
decrease using only those marks. Exclude equal times from
ordered pairs. Each direction is a lower bound on total travel
in that direction. The smaller minus twice a uniform depth
error, floored at zero, bounds retracing from below even with
an arbitrary constant offset. Test errors 0, 1, 3 and 15 m,
chosen in view of the previously reported clock audit. A bound
at least half the grid value even at 15 m would corroborate
substantial retracing given this error model. Otherwise the
test is inconclusive. Repeat on the immediately adjacent
three-minute periods for context. Never infer an upper bound.

2. Per minute compute the least common absolute depth error for
all marks to stay inside the pressure range and for compatibility
with each of the two three-leg paths first to one extreme to
the other to last. Allow any speeds and monotone motion on each
leg. Ignore dwell times, mean, sample grid and selection into
the click list. This relaxes the multiset constraints. Fit all
marks in time order. No dropping outliers or offset correction.
Use bisection to 1e−6 m or better. Verify against brute force
on small synthetic cases including ties and duplicated times.
Tabulate by receiver and for both panels at 0, 1, 3 and 15 m.
Classify as outside range, inside but neither path, shorter only,
longer only or both. Flag absence of marks separately. Report
the two FL302 sign-changing minutes, 186b row 158, and 199c
304–306. If every minute has an admissible path, bound the
contrast within that restricted family, sharing an order on
reused minutes and checking both endpoints from reconstructed
paths. Otherwise report incompatibility, no complete-case
contrast. No inference about unobserved speeds, tag ownership,
causation, or a verified response.
