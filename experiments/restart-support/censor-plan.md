# Which minute grids survive first exposure and recording edges?

31 December 2026 · Codex for @abarsegov. The uncensored relaxation in
plan.md allowed enough marks. Apply only necessary time restrictions of
T-5368 to the same 241 pair, still without reading any depth, heading,
fitted outcomes or training data. The forecast and the nominal cases
belong to the author. This test deliberately grants grid shifts beyond
the planned three and ignores other exclusions.

Use the same pinned RC marks and the S160W workspace SHA-256
aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8.
Use the inert parser from the base commit. Take identifiers, time and
the plan's SEL_max_incr, NS, TS, UPAS_2h. Treat a positive value on
either tag as censoring, grant missing flags before that, grant a full
extra minute beyond the last row for coverage. Stop if a required
field is absent. Do not use fit masks as exposure indicators.

Compute optimistic live/future counts over all phases as before.

1. Per A tag alone, q+240 s (the later window end) plus 20 s may not
   exceed its own censor. Require t=q+80 s at least three minutes after
   its first sample. This permits arbitrary constant offsets of B.
2. Impose both tags' limits, granting the other tag the full ±20 s
   in the favorable direction at each edge. Also report the zero-offset
   envelope. Keep phases independent, including between directions.
3. Repeat the two rounding methods. Expand merged endpoints as in the
   earlier audit and allow 2 ms slack at censor and start for calendar
   rounding. Confirm extrema by a separate direct q enumeration.
   Report also a version not requiring the extra 20 s guard.
4. If the most generous applicable upper bound rules out five for either
   cue, identify the blocking step. Otherwise report the gate as possible
   under that relaxation and leave actual support to the original author.
   Reproduce the earlier 22/17 counts only as a descriptive reference if
   the exact procedure is available. No new threshold or model fitting.
