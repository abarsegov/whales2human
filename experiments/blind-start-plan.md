# Can the beginning be recognized without the first timestamp?

22 December 2026 UTC · @abarsegov with Codex · 7d127634 · exploratory.
Motivated by [#1085's open onset question](https://github.com/DenisSergeevitch/whales2human/pull/1085#issuecomment-7935695158).
The [blind scanner](early-sound.md) recovered 117/122 early quiet
histories given the correct sites. It produced many extra triggers.
Now make an actual decision on **every** trigger. No first peak,
earlier role or count supplied at evaluation. Test whether recent
acoustic context helps distinguish a beginning from another pulse.

## Data

Keep both original 10 ms grid origins, primary at zero and sensitivity
at 5 ms, same 19 clips, hashes and date grouping. Fit on 20 May
2018 for 23 May, and vice versa. The same S04 recordings have
already been studied including their labels. No new holdout.
The target is a #1085 complete nonfocal cue onset (241 entries).
Also evaluate a separate any-annotated-coda onset model on the
same worksheets. These are annotations on one recorder, without
verified role or known recipient. Unknown pulses could be genuine.
No physical-use, responsiveness or causal claim.

## Decisions and models

1. At the first available scanner decision (grid center +25 ms),
   score its trigger without later data, approximately 20–30 ms
   after the detected peak. Check the peak scan on truncated samples
   and perturb subsequent samples. No label, clip identifier, timing
   inside the clip or competing future trigger in the predictors.
   Credit a trigger to a target within ±5 ms, greedily in time order
   to the closest unused target, earlier mark first. Include every
   target in recall even if the scan missed it.
2. Fit separate logistic ridge models with training standardization
   on each other date, intercept unpenalized, summed negative log
   likelihood plus 2 × sum of squared slopes. No class balancing.
   Baseline uses natural log absolute first difference at the peak,
   its square, log median absolute first difference in the scanner's
   50 ms background (floor 1), and log ratio. Context adds log1p
   counts of already available earlier peaks in the prior 100, 500
   and 2000 ms, log1p milliseconds since most recent and most recent
   at least half as strong, both capped at two seconds, and log
   level relative to the strongest prior peak in 500 ms (floor 1).
   No fitted terms from the scored date.
3. On training data maximize F1 across distinct score cutoffs,
   preferring the higher cutoff in a tie. Freeze it before applying
   to the other day. Report precision, recall, F1, average precision
   with missed targets in the denominator, detections per minute
   and the number matched under ±1 s target shifts. Keep shifts
   inside the same clip and report the number in bounds. Show
   incorrect alarms near other annotated starts, interior clicks
   and unmatched sites separately. These are evaluation labels only.
4. For the primary nonfocal model require precision and recall both
   ≥.50 and an average precision improvement of ≥.05 over baseline
   on **both** dates, and more matches than either shifted control.
   Otherwise reject this proposed onset rule. Report sensitivity to
   grid phase. As an upper bound for cutoff changes in these fixed
   scores check whether any threshold on the scored date itself
   reaches both .50 targets. Always retain the actual transfer score.
   No threshold chosen on test can be used as a live rule.
5. Report these results even if weak. Any separate B behavior test
   needs a new frozen plan and must avoid using the B target to
   identify the incoming click.
