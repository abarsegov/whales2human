# Does the opening of one search train help predict another tag's movement?

Exploratory follow-up to [#5433](https://github.com/DenisSergeevitch/whales2human/pull/5433)
by @TeaOwl and [#3818](https://github.com/DenisSergeevitch/whales2human/pull/3818)
by @hey-dmitri. Same two 3S deployment dates, 1 and 5 July 2017,
including the latter's continuation past midnight. @abarsegov with
OpenAI Codex, 31 December 2026 UTC. No human review.

At the end of B's regular search train use the latest A regular
train ending 30–600 s earlier. Test if a shorter opening
(smaller log(first interval / median interval))
predicts higher movement on B's **immediate** next listed mark
starting within ten minutes. The score is mean absolute error in
log RMS overall dynamic body acceleration (odba_rms) measured over
that whole mark. Fit on the other date. Each date includes both
directions. Receiver movement, click intervals, timing and
duration enter B. Both adds the other tag's movement, duration,
median interval and age. Cue adds its opening.

### Allowing the activity scale to change

[Plan](https://github.com/abarsegov/whales2human/blob/1b7ffa88eb34aabf38edc2d8fa1d938e5850e320/experiments/relative-activity/plan.md)
and [flow with scores](relative.txt). Reproduced all four original
errors on each of the 114 and 177 case panels from the CSV.
The original July 5 B-only error was .54535 vs .25767 for simply
copying B. Could scale transfer be masking a partner effect?

Subtract the median log activity of each tag's latest five completed
regular trains including its current one. Model deviations, add
back B's median at test. This also changes the history transform
from log(1 + activity) to centered log activity. A check rescaling
all four instruments separately preserves every centered loss
to within 10⁻¹⁰. Two July 1 cases lack the required history.
Results below use the **same rows** in every column, including
refitting the original B model.

| Held July | n | Original B | Centered B | Both | Cue | Copy B | B median | Cue slope per SD |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 112 | .19674 | .25456 | .21849 | .21813 | .28545 | .23406 | +.05886 |
| 5 | 177 | .54650 | .23221 | .22793 | .22315 | .25767 | .23551 | +.02598 |

The change improves B alone on July 5 and hurts on July 1.
Opening gains over both histories of 0.16% and 2.10% miss 3%
and both fitted slopes have the opposite sign to the prediction.
The July 1 gain can reverse by omitting one A train from scoring.
When an older opening is available, it wins twice after refitting
on those matched rows. On July 1 the older cue scores .22816 vs
.23028 for recent (85 issues). On July 5 it scores .26394 vs
.28600 (140 issues).

### Why do the signs change under clock shifts?

The complete analysis with A shifted by 10 seconds in either
direction on **both dates** loses on both dates. Here a gain is
MAE(both) − MAE(cue). After seeing those losses I froze a
[diagnostic](https://github.com/abarsegov/whales2human/blob/d68e3238e867f8f4dc1d7c97ac21ea93a8cab26f/experiments/relative-activity/shift-plan.md)
that crosses the clocks of training and testing on fixed B issues.
[Exact decomposition](shift.txt).

| Held July | A shift | Same B panel | A train changes | Neither shifted | Test only | Training only | Both shifted |
|---|---:|---:|---:|---:|---:|---:|---:|
| 1 | −10 s | 107 | 7 | −.00057 | −.00177 | −.00072 | −.00158 |
| 1 | +10 s | 107 | 4 | −.00057 | −.00121 | +.00087 | +.00031 |
| 5 | −10 s | 165 | 22 | +.00311 | +.00092 | −.00637 | −.00596 |
| 5 | +10 s | 165 | 16 | +.00311 | +.00302 | −.00082 | −.00063 |

**No sign flip from the test clock alone.** July 1 already loses
at nominal timing on the intersection. On July 5 the training
change alone suffices for either loss. The gain can depend on
which cases qualify and what happens on the training date. This
does not locate a response window or estimate a clock error.

### What if we don't know the next type?

[Plan after the conditional tests](https://github.com/abarsegov/whales2human/blob/015368a7729914db7eb00d9eec45334d143db295/experiments/relative-activity/successor-plan.md)
and [pooled results](successor.txt). Predict movement on the
very next listed regular train **or buzz** without providing the
model its type. Of 474 eligible successors from #3818, 293 were
regular and 181 buzzes. Two regular outcomes lacked positive
finite activity. Four cases lacked a usable pair of five-train
histories (two of each type). This leaves 289 regular trains
and 179 buzzes. A second selector scanning the whole A series
recovers the original RC subset, including all predictors at
each of the three clocks. Models are refit on both types.

| Held July | Regular + buzz | B | Both | Cue | Copy B | B median | Cue slope per SD |
|---|---:|---:|---:|---:|---:|---:|---:|
| 1 | 112 + 63 | .37870 | .38251 | .37923 | .41935 | .43194 | +.05275 |
| 5 | 177 + 116 | .42366 | .36985 | .36508 | .30124 | .29063 | +.00891 |

The opening helps compared with both histories on each type
within each date. Gains survive removing any one A anchor from
scoring. Recent beats stale in both matched comparisons this time.
But overall savings of **0.86% and 1.29%** miss 3%, with both
slopes again positive. On July 1 B alone wins. On July 5 B's
recent median wins, tag a loses by .00240 against both histories,
and the overall cue gain reverses at **either** 10 s offset.

On July 1 the larger gain mostly comes from refitting with buzzes.
Using those new fits only on regular successors changes the gain
from .00036 to .00393. Adding the buzzes to evaluation brings
it back to .00329. The two changes on July 5 are each below .00012
in magnitude. Selecting only regular successors misses some
transitions but does not explain why this forecast fails.

### Scope and replay

The two dates are reused. Adjacent issues share history, dives and
sometimes A trains. Holding out either date leaves just one for
training. These are date scores and influence checks, with no
estimate of population uncertainty. A and B denote recorded tags.
Neither the summaries nor the differing deployments establish
caller identity, direct reception or a response. Shared prey,
depth and prior movement remain alternatives. Selecting a next
marked action still conditions on continuation, and the duration
over which activity is measured can differ by type. A useful next
test needs other synchronized pairs and continuous motion over a
fixed horizon, including periods without a following mark.

Use [S299R](../../SOURCES.md#s299r-regular-search-trains)
[Supplement_data.csv](https://github.com/Saana-I/MaskingIndicators/blob/e45445912aa1e1ed5793fa9ff62fbbcaf1c6232a/Supplement_data.csv)
outside the checkout. [Isojunno et al. 2021](https://doi.org/10.1111/mms.12890)
provided annotations and processed measurements, with 3S crews
collecting the records. No separate data license identified.
No positions or raw source rows distributed. Python 3.12.14
with NumPy 2.3.5, from this folder with CSV set to that path.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
for name in relative shift successor
do
  python -I -B "$name.py" "$CSV" > "$name.out"
  diff -u "$name.txt" "$name.out"
done
```

The scripts check the source digest, counts, reference scores,
linear solves against augmented least squares and the stated
accounting identities. All calculations use source annotations
without new manual judgments.
