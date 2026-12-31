# FL230 · Does the update predict a specific return?

31 December 2026 UTC · @abarsegov with Codex. Exploratory after
@SeiOkami's [#5395](https://github.com/DenisSergeevitch/whales2human/pull/5395)
at 85f297da6 and [#4503](https://github.com/DenisSergeevitch/whales2human/pull/4503).
Same Pacific archive and known +0.000936 nats. If form A precedes a
distinct form B, increasing A's predicted probability can help just
because some non-B form from the preceding minute is likely to recur.
Does the update improve the choice **within** that set?

## Reproduce the roster and forecasts

Use [the original plan](https://github.com/SeiOkami/whales2human/blob/bd29ea23932efc6c9524a08bbb2f6637e4d4163c/experiments/recheck-pacific-lag-two-form/plan.md).
S02 Pacific table v2 (Hersh et al., OSF 9hwmj) SHA-256
96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf.
Bermant et al. S20 supplement S7, overlapping, via @crimeacs's
[T-4403](../pacific-clock/README.md) times.csv and days.csv at
78a081996c67239df27178f3bed317eab64bed8d, respectively
8a3c75b2b22ca31cbd407d175183861f3b52398fb1b7198bf5cf2c0f97ddce01 and
d750019439c6c0617c155c906fe07f11bde06934f6fae860fbdaaf7577ad6fe6.

* Strip UTF-8 fields. Missing tokens are empty, NA, #N/A, NaN and
  UNK ignoring case. The 24,237 source rows give 100 nonmissing types.
  Link all years 1985–2000 sharing nonmissing grpvar transitively before
  date screens, including year-only rows for linkage. Use the 16,219
  distinct 1-based S02 locators of the S20 clock. Require 1985–2000,
  literal Gregorian date, integer year agreement, complete positive
  equal etp, ours, matched counts with identical date rosters, no
  doubled flag in either clock table. Exclude June 1992 through April
  1993. Year-only and year-disagreeing rows cannot be endpoints.
  Compare stripped coda numbers as text allowing equivalent unsigned
  ASCII integers in the archive join. Require date-unique present text
  number, present type, gaps same, one-second step, no note, 3–10
  clicks, first n−1 finite decimal gaps >=0.015 s, rest absent or zero.
* Sort all original stamps by second, split at midnight or gaps >300 s.
  Keep ties and invalid slots as barriers. Mark both usable rows of
  pairs within two seconds, including ties, with equal click count and
  all gaps within 0.001 s. For consecutive singleton usable unflagged
  A, B, C require 2–10 s per step and A and B each strictly shorter
  than the following gap minus one second. A and B differ in type.
  Issue at B completion conditional on this retrospective sample.
  Count H over usable singletons in [B−60,B), copy flags through B
  only for history. Include A. Require >=4 marks and >=2 distinct
  non-B types. Keep dates with >=5 cases. Also repeat the complete fit
  for the original disjoint sensitivity, greedily taking earliest C
  without sharing any A,B,C bucket per session before the date floor.
* Hold out a whole linked year block. Use training weights N/(D times
  cases on that date) over D dates, N cases. Normalize training target
  counts plus one per type to p. Normalize H+4p, multiply B mass by
  exp(r) and normalize. Choose r from −1 through 5 by tenths minimizing
  weighted training log loss. Given current B, multiply non-B masses
  by the ratio (observed+5)/(expected+5) clipped to [0.25,4], using
  weighted observed and repeat-model expected target counts. Normalize
  to P. Fit exp(s) on A only by the same rule with s from 0 to 2 by
  tenths, giving F. Use first candidate within 1e−12 of best mean.
  Stop on failure to recover 559 cases, 34 dates, six blocks, 133
  returns and both losses within 1e−6 of 3.050963 and 3.050027.
  Check disjoint 312 cases on 21 dates and gain −0.001961.

## Attribution without another fit

Let S be the set of types other than B in H. At each decision split
log(F[C]/P[C]) exactly into the binary gain for membership in S and
the remaining conditional gain within S. Outside S the conditional
gain is zero. This holds for any membership probability, and uses
no future information to construct S. Also compute conditional gain
by normalizing both distributions inside S. Verify per-row equality,
including the independent binary score for C=A, to 1e−10.

Report mean contributions per forecast, equally weighting dates,
the number in S and year-block means. For support require >=0.01 nats
of conditional contribution **per original decision**, positive on
at least three quarters of blocks, positive after removing each block
from the held predictions, and positive on disjoint triples. Report
the range after removing each block. No significance claim or new
holdout. Decomposition alone cannot give a fair order-blind forecast
because F(S) can depend on A. Next compare an explicit forecast using
the same history without A's position. No speaker attribution.
