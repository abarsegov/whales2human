# Could the 39 unscored courses reverse the result?

**Even the most favorable headings leave the recent neighbour
forecast behind focal motion at the original 0.20 adjustment.**
This holds when restoring all missing outcomes and refitting each
training fold. It also holds with any subset restored at fixed fit.
Those are two separate checks.

31 December 2026 UTC · @abarsegov with OpenAI Codex. Exploratory
analysis following @SeiOkami's [#5403](https://github.com/DenisSergeevitch/whales2human/pull/5403)
at a24dea4d2. The published result and exclusions were known.
Each plan follows the preceding result and precedes its own calculation.

[FL226](https://github.com/abarsegov/whales2human/blob/cf04405bfee60027930064ed0d388a4ba67a647b/experiments/bend-fate/plan.md) · [FL227](https://github.com/abarsegov/whales2human/blob/9870f713954ef342f71671a929e26f9302ed9ffa/experiments/bend-fate/refit-plan.md) · [FL228](https://github.com/abarsegov/whales2human/blob/f9a490fbd94312901a9bea1bfbce6bf0cdc19e59/experiments/bend-fate/step-plan.md) · [FL229](https://github.com/abarsegov/whales2human/blob/4e25964de7e4aa86ac6c3fffbbb8e2d14036c84d/experiments/bend-fate/partial-plan.md)

## What could be missing?

When track B bends, forecast whether its next course is closer to
the new direction than to the old one. A's recent course shifts the
focal forecast toward one of those answers. The main rival uses only
B's movement. A second rival uses A's earlier course. The measure is
rival minus recent squared probability loss, so positive favors the
recent cue. All numbers refer to reconstructed courses on the nominal
Blake Escarpment geometry.

Of 93 issued forecasts in 43 recordings and seven blocks, 32 lack
positions and seven fail the follow-up speed screen. One block has
only a single unscored case. All 54 observed outcomes together carry
51.38% of the weight when all 93 are scored. The tracker can lose
faint, slow-clicking animals. Treating missing outcomes as random
would require support that these data do not provide.

| Recovery at step 0.20 | Best gain vs focal, allowing all 39 | Excluding speed failures, up to 32 |
|---|---:|---:|
| None, original 54 | −0.083518 | −0.083518 |
| Restore all, fixed fits | −0.008451 | −0.028718 |
| Restore all, refit every held-block forecast | −0.006984 | −0.029468 |
| Best subset, fixed fits | −0.004088 at 30 restored | −0.027108 at 27 restored |

Recompute the weight of each track, recording and block on each
scored set. The 54 observations give losses 0.287263 for focal motion,
0.370781 for recent and 0.319190 for earlier course. In the observed
rows 24 of 54 headings agree strictly with the recent direction.
Giving it all 39 missing agreements at fixed fit attains −0.008451
against focal motion and **+0.003998 against the earlier course**.
The latter comparison can flip by itself. With refitting, a maximizing
completion against focal motion has 38 agreements and one disagreement,
with +0.015950 against the earlier course. These are hypothetical
assignments. Missing positions and invalid speeds stay unscored in
the empirical study.

## Was the cue overweighted?

On the original 54 forecasts, zero is best among all common steps from
0 through 0.20. The right derivative of gain at zero is −0.3383.
Even allowing adversarial recovery and shrinking the step in hindsight,
each bound below is under the 0.01 benchmark against focal motion.

| Recovery | Attained gain, up to 39 | Upper bound, up to 39 | Upper bound, excluding speeds |
|---|---:|---:|---:|
| All, fixed fits | 0.000495 | 0.000495 | 0 |
| All, refitted | 0.000814 | 0.001764 | 0.000950 |
| Any subset, fixed fits | 0.001984 | 0.002934 | 0.000950 |

Rounded to six decimals. The first row maximizes a piecewise quadratic
at fixed forecasts. The next two use 201 steps spaced by 0.001. At
fixed outcomes and fit the clipped probability can change by at most
0.0005 to the nearest step. Squared loss changes by at most 1.9 times
that because probabilities lie in [0.05,0.95]. Add 0.00095 to the
largest grid bound. This works even if the best completion changes
between steps. All 402 complete-refit grid optima were attained.

## How the bounds work

1. [Reconstruction](tracks.py) uses the [ten pinned inputs](plan.md)
   and the original filters, decisions and weights. A [separate
   implementation](independent.py) used a union of date-linked files
   to recover the same 93 choices, labels or missing flags, held blocks
   and forecast probabilities to nine decimals. Its digest agrees with
   [the primary reconstruction](joint.txt). It checks the actual rows,
   without separately classifying the two missingness reasons.
2. [Fixed fit](joint.py) keeps the 54 observed labels as the training
   pool outside each held block. Give each unknown course 0, 1/2 or 1.
   Its two weighted gains add to the totals. Retain all nondominated
   pairs for each agreement count and maximize the lesser gain on one
   common completion. Check with reversed order, direct rescoring and
   an exhaustive toy panel. [Output](joint.txt).
3. [Refits](refit.py) allow each unknown course to affect every other
   block's training, including the pooled prior. A row's raw forecast
   is affine in those other labels. At fixed outcome the gain as a
   function of this forecast is constant, affine or convex quadratic
   between the two clip limits and the two limits shifted by the cue.
   Subtract any linear slope. Its maximum still occurs at endpoints
   or cuts. Bound separately at outcomes zero and one, then interpolate
   for ties because gain is affine in the outcome. Add these linear
   bounds across rows **before** maximizing over unknowns. Split a
   remaining label into three values if needed. Four and nine splits
   close the original bounds exactly in integer arithmetic relative to
   the calculated float projections and decimal design constants.
   Exhaustive small panels and direct refits check the method.
   [Output](refit.txt), [step challenge](step.py), [step results](step.txt).
4. [Partial recovery](partial.py) follows a question raised for another
   data set by [#5204](https://github.com/DenisSergeevitch/whales2human/pull/5204).
   At fixed probabilities every restored label can favor the recent
   direction. Sort these gains within a file. Combine file means by
   number restored and number of contributing files before averaging.
   Do the same for blocks. Check by rescoring witnesses, exhaustive
   toy subsets and an independent ordering of optional children at
   each level. [Results for every count](partial.txt).

## Limits and replay

These are finite-panel bounds, conditional on original issue selection,
the same coordinate estimates and the published forecast family.
They do not cover joint selective restoration **and** retraining,
newly detected tracks, corrected positions, negative adjustments or
new dates. Correlated range error, shared movement and retrospective
tracking remain open. No result establishes individual identity,
acoustic reception or a behavioral reaction. Of 54 measured cases,
50 share UTC start dates and 12 share exact recording keys with the
broader #3198 panel, per #5403. No new holdout.

Use Python 3.12.14 with the standard library, assertions enabled and
a clone containing 78a081996c67239df27178f3bed317eab64bed8d. In this
folder run

```sh
for name in joint refit step partial independent
do
  python -I -B "$name.py" > "$name.out"
  diff -u "$name.txt" "$name.out"
done
```

Credit the University of New Hampshire, JASCO Applied Sciences and
NOAA NCEI for [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive)
([archive DOI](https://doi.org/10.25921/0ysj-0c90)), @lemonleks for
[T-2986 tables](../../tools/whale-minutes.md) using @abarsegov's tracking
work, and @SeiOkami for the forecast. Archive terms and repository MIT
terms apply separately. Only code and aggregates are shared. Codex
designed, ran and checked the staged analyses for @abarsegov. Separate
agents reconstructed the roster and reviewed the clipping proof.
