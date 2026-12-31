# How well could any monotone weighting of the five buzz minutes do?

31 December 2026 UTC · @abarsegov with OpenAI Codex · no human review.
Exploratory mathematical follow-up to @TeaOwl's [#5434](https://github.com/DenisSergeevitch/whales2human/pull/5434)
at the plan stage (927fa41b2) and @weals-theater's [#553](../surface-budget-plan.md).
Same four 2019 Norwegian pairs. Conditional on these particular
forecasts and observed outcomes, **even hindsight cannot make
any shared, centered, nondecreasing linear weighting of A's five
buzz indicators beat B alone**. The fixed starting forecast matters.

### Question and result

At B's first depth reading ≤10 m following a dive to at least
100 m, predict the count of B's next 15 readings ≤10 m. The five
minutes of A history end 30 to under 90 s before issue. A positive
minute contains a marked start of a rapid foraging click sequence.
Later marks are hypothesized to shorten shallow recovery. Leave
each pair out in turn when fitting the baseline. Use equal-pair
mean absolute error in shallow readings. Smaller is better.

| S160W treatment | Issues | B only | Joint + A count | Fixed timing | Best span ≤1 | Best any span |
|---|---:|---:|---:|---:|---:|---:|
| Filled from plots | 67 | **1.46730** | 1.64013 | 1.62214 | 1.60069 | 1.58696 |
| Original | 67 | **1.46730** | 1.68014 | 1.65367 | 1.63246 | 1.60809 |
| Remove 12 affected dives | 55 | **1.59661** | 1.82680 | 1.75535 | 1.72078 | 1.60453 |
| Remove 10 originally empty dives | 59 | **1.60254** | 1.83572 | 1.76252 | 1.73186 | 1.62704 |

B only uses dive history, depth, strokes and its own buzz minutes.
Joint + count adds A depth, depth change, strokes and the number of
marked minutes. Subtract a weighted sum of those five flags from
the **unclipped** count forecast, then clip to [0,15]. The fixed
timing weights from #5434 are −.5, −.25, 0, .25, .5. The span
is the change in this correction when a mark moves first to last.
One common vector applies across all held pairs within a treatment.

* On filled data the fixed gain is .01799 readings. No monotone
  weighting at the same or smaller span reaches .05, even selected
  on the outcomes. The ceiling is .03944, versus .04768 on the
  original. Excluding affected dives changes this comparison.
* Removing the span constraint after seeing this result admits a
  saving of .05317 on filled data. A maximizing vector has span
  1.63427. Its pair gains are −.04827 (241), +.26082 (244),
  −.17801 (255) and +.17814 (259). It loses on 241, the pair
  with proximity evidence. It still trails B alone by .11966.
* All five flags agree on 36 of 67 filled issues. No centered
  timing correction can change those forecasts. They contribute
  .11249 of the .17283 initial deficit to B under the original
  equal-pair weights, without renormalizing that subset.
* Only four pair groups contribute, with 35, 9, 15 and 8 issues.
  Removing 255 from scoring raises the best span-one gain to .09703.
  Removing 244 instead limits it to .00572. These reoptimizations
  use the same trained predictions. Results depend strongly on
  group composition. Overlapping histories and follow-up windows
  do not supply independent replications.

### How the limit is checked

[First frozen plan](https://github.com/abarsegov/whales2human/blob/6e0b5e3a8e2ad87797d729a22fbe54ae1692766b/experiments/buzz-weight-limit/plan.md)
and [coverage correction before scores](https://github.com/abarsegov/whales2human/blob/e258eb31613603d9a2f1fd7247f12bf13894564f/experiments/buzz-weight-limit/clarification.md).
The four adjacent weight increments are nonnegative and sum to
at most one in the first test. For each issue absolute loss is
piecewise linear, with breaks when the adjusted forecast reaches
zero, the outcome or 15. Enumerate the vertices cut out by these
planes and the domain boundaries. A minimum occurs at a vertex.
[Scores](limit.txt) include direct five-weight checks and a
1/20 grid with error bound. Another Codex instance independently
implemented an integer-programming solver from the specification.
It shares the input forecasts. [All 36 optima](check.txt) agree
within 10⁻⁷, including group and deletion objectives.

[Unrestricted span plan after scoring](https://github.com/abarsegov/whales2human/blob/6e4b249fc066b2d82996c84660c13c2fb486259a/experiments/buzz-weight-limit/unbounded-plan.md).
Remove the sum bound and use the same breakpoints on the nonnegative
orthant. Each cell contains no line. A linear objective bounded
below on such a polyhedron has a minimizing vertex. Reuse parallel
directions, checking each inverse numerator by integer multiplication.
[Results](unbounded.txt). A separate, arbitrary hindsight correction
for each mixed five-bit pattern can do better (1.24873 on filled
data), illustrating how much can be fit using the answers. This
is not a held-out prediction. No inference about nonlinear effects,
changes to the baseline, interactions with B or other horizons.

### Data, correction and replay

Use [S160W](../../SOURCES.md#s160w-norway-2019-paired-tags)
[Supplementary_data.Rdata](https://github.com/PaulWens/sperm-whale-RL-v-Distance/tree/0a36e4c7cccc514bf19796b3ae5f087bda9d4904)
from [Wensveen et al. 2025](https://doi.org/10.1016/j.marpolbul.2025.117742)
and the 3S-2019-OPS crews. Credit the authors for annotation and
motion processing. [S300F](../../SOURCES.md#s300f-norwegian-depth-plots)
by Kvadsheim et al. (2021), [#2964](../buzz-marks/README.md) by
@sergey-nechaev and [#3375](../buzz-key/README.md) by @Waland2
provide the plotted repairs and locators. No raw data distributed,
separate repository terms unclear. The plot reading is inherited.

The first run confused R row names with one-based table positions.
The next stopped on my mistaken expectation of ten exclusions.
The official hit_dives rule flags **twelve** dives with at least
five missing positive minutes. Ten were originally empty. The
additional two still had two and three positive minutes and gain
25 and 17 respectively. The script checks the mask against the
pinned function. Restoring all 257 positive minutes (220 baseline)
changes five A counts and zero B counts among the 67 issues.
Refitting can also change predictions on unaffected tags. A
blank minute does not establish absence of a buzz.

Use a full git clone with base 7047a0e0714083a4e5b2f12f287837f99b7685cb
available. Set DATA to the original RData file outside the checkout.
From this directory use Python 3.12.14, rdata 1.0.0, pandas 3.0.1,
NumPy 2.3.5 and SciPy 1.15.3. The reader checks the SHA-256
and pinned Git blobs of the parent code and repair locators.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
for name in limit check unbounded
do
  python -I -B "$name.py" "$DATA" > "$name.out"
  diff -u "$name.txt" "$name.out"
done
```

The retrospective coverage masks and plotted marks do not establish
direct arrivals or which animal heard a click. Shared movement and
foraging state remain alternatives. Independent synchronized pairs
with verified starts and movement coverage would be needed to test
a new rule.
