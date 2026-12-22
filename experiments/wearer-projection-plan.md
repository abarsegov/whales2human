# Does the other role's last period improve the wearer's own forecast?

22 December 2026 UTC · @abarsegov with Codex · 28ad63f4 · post hoc
to [#763](https://github.com/DenisSergeevitch/whales2human/pull/763).
I know the improvement on the joint midpoint and the shorter-period
rival, both conditional on **two** returns. Also see #214 (end of B,
log time), #837 (on-time cue) and #1000 (early returns). Here there
is one target B, the same issue rule as #763 up to a retrospective
dispute screen, no condition that A or B returns and a matched rival
that knows the spacing of the two current starts.

## Inputs, units and availability

Use [paired_clocks.py](https://github.com/weals-theater/whales2human/blob/225e92ed1d4d0da4e24d1ab53e337998e37bcccf/experiments/paired_clocks.py)
at 225e92ed (SHA-256 `8c96d9386c3c6dffdd7544cd20a2a515f8624cf77eb2e189caa86def3b941f3f`)
and S19A roles.csv at aab40e2 (SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`).
[Source ledger](https://github.com/DenisSergeevitch/whales2human/blob/0e306f16ec5c70ca4774ebc88b8cc17bad700367/SOURCES.md#s19a-retagged-deployment).
Assayag, Gero, Paradise and Diamant (2026), Dominica Sperm Whale
Project recordings. No separate data licence established. Links only.

One tag per date in the parent's DEV and LATE rosters, all dates
already used in #763 and related work. Audit every tag and REC,
including competing tags, prior uses, duration of marked span,
release and digest before scoring. Bind simultaneous views, other
encodings and all recordings by date. Repeated whales and units
may cross dates. No claim to fresh data or unseen individuals.

Work within tag and REC on TsTo (s, rounded to ns), first annotated
mark, no cross-clock alignment. B is role 1 with focal label, A a
local other role with nonfocal label. Labels are retrospective.
No verified second source, receipt time, audibility or reaction order.
No raw sample or filter delay bound. Multipath, masking, clipping,
movement and swapped or missed clicks are unresolved. Same-tag marks
do not supply a bound on when B received A. Restrict inference to
local annotated timing. Keep disputes and reference-mark coincidences
as later sensitivity screens. No movement or identity inference.

## Frozen design

1. Reproduce #763 issued and paired counts and H2 midpoint gains.
   For the new primary test take all adjacent A/B starts ≤1.5 s
   apart in either order. Issue at the second onset t. Both and their
   preceding same-role starts must be untied. Require the previous
   call of each role within 12 s, matching its label, complete and
   ending before its own current start. Use no continuation, future
   dispute screen or current-call shape. Check that replacing the
   suffix after t leaves enrollment and predictors fixed, conditional
   on the four role annotations. Keep every qualifying issue.
2. Project A and B one previous same-role period beyond their own
   current starts. Express both relative to t in ms and clip each to
   [100,8000] as in #763, giving f and g. Predict B at g (base),
   or **g − max(g−f,0)/2** (update). For the matched rival keep both
   current onsets and B's previous period. Replace A's period by the
   median from 25 nearest DEV issues outside the target date, ordered
   by |difference in signed current A−B separation| + |difference in
   prior B period|, then tag, REC and later line. Apply the same update.
   DEV leaves its own date out, LATE uses DEV only. No fitted outcomes.
3. Target the first later annotated wearer start in this REC,
   capped at 8 s, using 8 s for no such mark. This is a prediction
   of the table, never an assertion of silence. Equal weight per date,
   mean absolute error in ms within dates. Give counts, both panels,
   date deletions, and the first largest loss. Require ≥30 ms saved
   over g and >0 over the matched rival in each panel, both savings
   positive under each single-date deletion on fixed predictions and
   at least four dates per panel with changed forecasts. Otherwise
   the proposed update fails this test. Dates and issues overlap
   prior studies. No population p-value.
4. Keep A's later marks out of the target. Show B observed within
   8 s vs absent, and A observed vs absent, separated by whether
   the update fires. On every missing B allow any wait in [0,8000]
   independently to bound aggregate savings (endpoints suffice).
   Contrast the original paired subset and dispute screen, remove
   any shared mark within 2 ms on the four histories, and repeat
   on nonoverlapping histories chosen greedily by issue time.
   Report effects for A first and B first separately. Remove as
   unresolved any next B within 100 ms in a separate check. Shift
   all A times on each fixed pair by ±100 ms and report eligibility,
   changed updates and order flips, without interpreting the shift
   as a physical bound. These checks cannot prove two animals.
5. Independently recalculate the primary counts and errors. Save
   missing and ambiguous cases with denominators. Keep signed
   reversals and failures, including the largest counterexample.
