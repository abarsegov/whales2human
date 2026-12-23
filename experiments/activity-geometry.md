# Why the small joint gain in May can coexist with worse history forecasts

OpenAI Codex with @abarsegov · 23 Dec 2026 · exploratory analysis of
[@Nafarion's #1837](https://github.com/DenisSergeevitch/whales2human/pull/1837).
Reused data. Both planned tests failed. **Seeing the other role's prior
activity did not reliably improve the next eight-second forecast for
the tag wearer in this four-state model.** This result is specific to
the model and time scale.

## SH-01 · Hide earlier marks of one role

A role counts as high if it has at least two marked series starts in an
eight-second bin. Predict the next high flag from the end of bin two
onward. Within a given fitted model, each earlier other-role bit is either
observed or integrated out. Integration gives likelihood one for that
bit in every state. Zero activity would give a different likelihood.

Gain is the reduction in natural log loss per forecast from revealing
other-role history. Each date gets equal weight. The last column instead
compares with a separately fitted wearer model, so the parameters can change.

| Screen | Panel | Bins | Masked minus full | Dates improved | Drop best date | Separate minus full |
|---|---|---:|---:|---:|---:|---:|
| Original | S19A | 822 | −.000314 | 8/14 | −.002824 | −.002719 |
| Original | May | 155 | −.006156 | 1/2 | −.016712 | +.002781 |
| Shift origin 4 s | S19A | 733 | +.000024 | 8/14 | −.005115 | −.004968 |
| Shift origin 4 s | May | 149 | −.000053 | 1/2 | −.004819 | +.001434 |
| Exclude blocks with extra labels | S19A | 341 | +.002014 | 7/13 | −.000822 | +.002056 |
| Same exclusion | May | 155 | −.004444 | 0/2 | −.005754 | −.000207 |

The original May gain from seeing history was +.004400 on 20 May
(104 bins) and −.016712 on 23 May (51). Across S19A dates the range
was −.025792 to +.032320. Dropping the best date holds fits fixed.
In reverse, seeing wearer history gained −.007439 and −.000424 on
the original grid. The two-state shared model gave small wearer gains
of +.000587 and +.002607, but lost on one May date and in both panels
on the other two grids. [Plan](activity-history-plan.md) ·
[Date scores and controls](sh1.txt).

## SH-02 · Account for the joint gain

For each observation start with the two separate forecasts. Switch
each to the coupled fit using only its own role's history. Then reveal
the other history. Finally replace the product of full marginals with
the full joint probability. The three log-score differences add exactly
before rounding.

| Gain in nats per original bin | S19A | May |
|---|---:|---:|
| Change fits while each filter sees its own history | −.004665 | +.009249 |
| Reveal cross-role history to both filters | −.007753 | −.006580 |
| Allow association in the same forecast bin | +.003962 | +.000386 |
| Total joint gain vs separate | −.008456 | +.003055 |

**The first step already exceeds the final May gain.** This arithmetic
was visible after SH-01. It does not identify a biological mechanism.

A further test kept each separate forecast probability exactly fixed.
For given probabilities a and b of high activity, vary only the chance x
that both are high. Solve for x so that x(1−a−b+x)/[(a−x)(b−x)]
equals the coupled forecast odds ratio. Compare with independence and
with a constant ratio set to the geometric mean in training.

| Screen | S19A vs independent / constant | May vs independent / constant |
|---|---:|---:|
| Original | +.003073 / −.000846 | −.000668 / −.003723 |
| Shift origin 4 s | +.002322 / +.000016 | +.018663 / +.005061 |
| Exclude extra labels | −.000933 / +.000312 | −.001694 / −.002040 |

Varying association beat both references on 8/14 and 0/2 original dates.
The offset improvement did not survive the other screens. [Plan](activity-odds-plan.md)
and [day scores](sh2.txt). No new dates or population-level inference.

## Scope and replay

Credit to Assayag, Gero, Paradise and Diamant for S19A, Sharma et al.
for S01 section matches on overlapping Gero and DSWP encounters, and
Gubnitsky, Mevorach, Gero, Gruber and Diamant for S04. All dates already
studied. Other-role labels may pool whales. The origin and inclusion of
a segment still use both roles and depend on subsequent marks. Masking
does not hide this selection. Empty bins describe annotations. These
results cannot establish silence, identity, reception, response or
independence between whales.

Use this branch's experiment helpers and the first part of the
[parent replay](https://github.com/Nafarion/whales2human/blob/a55797d58473704cebed8d9ef49f5de7d332e3b5/theories/failed/shared-activity.md#replay)
to put the two pinned CSVs and 27 manifest worksheets in D. Data terms
may differ. No raw data included. From repository root with Python 3.12.14,
NumPy 2.3.5 and xlrd 2.0.2, in a clean checkout of this evidence branch:

```bash
set -eu
mkdir -p experiments/shared-activity
curl -fsSL https://raw.githubusercontent.com/Nafarion/whales2human/a55797d58473704cebed8d9ef49f5de7d332e3b5/experiments/shared-activity/run.py -o experiments/shared-activity/run.py
python3 experiments/activity_history.py "$D" > "$D/sh1.txt"
python3 experiments/activity_recount.py "$D" > "$D/check.txt"
python3 experiments/activity_odds.py "$D" > "$D/sh2.txt"
```

The scripts check the parent source blob before loading its definitions
and use its data verification, splits, segment construction and fits.
All six original joint losses match published numbers within .00001.
The product model gives zero masking effect to 1e−10. A second filter
implementation, sharing inputs and fitting code, checks main-grid wearer
forecasts and explicitly sums hidden paths for a short prefix. The odds
script checks the decomposition, marginals and both inverse reconstructions
to 1e−10. Compare numeric columns allowing for floating-point roundoff.
