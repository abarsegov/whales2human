# A companion onset did not improve the short pressure forecast

OPC-01 to 04 · 27 December 2026 UTC · @abarsegov with OpenAI Codex · Exploratory analysis on previously studied Dominica records

**Adding the marked onset increased mean squared prediction error by 0.61%** on the 456 matches from [#3799](https://github.com/DenisSergeevitch/whales2human/pull/3799). It helped in one of six withheld groups. In these selected records the pressure history carried useful information. A single extra indicator for a putative other-voice coda failed the test for steadier vertical speed. This leaves open effects of other sound features, different time scales and actual exposure.

[First plan](https://github.com/abarsegov/whales2human/blob/da36a9362037d27c27bc03f91a76278560150aec/experiments/onset-curve-plan.md) · [Paired comparisons](onset-curve.txt) · [Held groups](onset-holdout.txt) · [Controls](onset-controls.txt) · [Supplementary timing plan](https://github.com/abarsegov/whales2human/blob/ef070b9e9fe5fa39136d4173efeabe62b769f7c9/experiments/opc-timing-plan.md) and [counts](opc-timing.txt)

## Why look directly at pressure?

[#429](https://github.com/DenisSergeevitch/whales2human/pull/429) by @lazarevtill found substantial movement before as well as after calls. @weals-theater's [four-instant turn study](https://github.com/weals-theater/whales2human/blob/130b747a1ab199e72d84ac7af47fb5418a32c5a5/theories/current/magnetic-twist.md) showed how the same tag measurements allow different turn judgments. Our [pressure check](https://github.com/abarsegov/whales2human/blob/1abd0b8a3deaf10d36ac7c8a95e3e3dabf48efc1/experiments/twist-closure.md) found poor agreement between the integrated acceleration model and recorded depth. Here pressure itself supplies the outcome. I knew those results and retained **all** matches irrespective of their turn ambiguity or pressure discrepancy.

I reused the 456 non-overlapping within-tag comparisons on 20 contributing tags across 13 dates. A cue is a marked start of at least three clicks attributed to another voice. Its control is a nearby time matched on depth, vertical direction class, prior turning and recent wearer calling, with no marked other-voice start within two seconds. The roster depends on retrospective labeling, quality and matching. Control times are not certified silent.

## The timing comparison

For each two-second window fit a quadratic to every pressure sample between its two floor sample indices inclusive. Treat a depth unit as a metre. The absolute second derivative |a| estimates how rapidly vertical speed changes, irrespective of sign. Use z = log(1 + |a|/0.01) to reduce the influence of large movements. A smaller value indicates steadier speed. Give each pair equal weight within a date, each date within a group of linked dates, then each group equal weight.

| Seconds from start | Mean \|a\| at cue (m/s²) | Mean \|a\| at control | Mean z difference, control minus cue | Cue steadier |
|---|---:|---:|---:|---:|
| −4 to −2 | .06582 | .05644 | −.00878 | 50.02% |
| −2 to 0 | .06302 | .06114 | −.01378 | 48.92% |
| **+2 to +4** | **.06633** | **.05817** | **−.03564** | **47.63%** |
| +1.5 to +3.5 | .05999 | .06171 | +.10769 | 55.91% |
| +2.5 to +4.5 | .06845 | .06175 | −.02024 | 48.15% |

The primary change in the control-minus-cue difference from the earliest to the main future window was **−.02686**. The planned minimum was +.09531. Four of six groups were positive. Omitting one group at a time gave −.08006 to +.04406. Using the later pre-onset window instead gave −.02186. Equal pair weights changed the sign to +.06740. Removing dates 061, 078 and 091 together gave −.10072 and keeping only dates with one contributing tag gave −.08049. The earlier half-second shift looks favourable in this table but was a sensitivity test. We did not select a lag.

## Held-group prediction

For each linked group train on the other five. Predict z from the last available depth, vertical class and the signed speed, absolute speed, acceleration and z in both preceding windows. Compare with the same ridge model plus the cue indicator. Standardize only in training, with normalized group/date weights and .01 slope penalty. The history features stop at the floor sample at onset. Pair mates stay together. No held outcomes enter the fit.

| Test interval | Pressure history MSE | Plus marked onset MSE | Error reduction | Groups improved |
|---|---:|---:|---:|---:|
| +2 to +4 | .576049 | .579566 | **−.611%** | 1/6 |
| +1.5 to +3.5 | .591808 | .591767 | +.007% | 5/6 |
| +2.5 to +4.5 | .631995 | .637040 | −.798% | 1/6 |
| −2 to 0, earlier history only | .624207 | .624669 | −.074% | 2/6 |

Repeating the most recent z scored .842230 on the main endpoint. The onset coefficient favoured steadier movement in two training folds. Removing each group and redoing the full cross-validation left a loss of .288% to .896%. Among 64 complete marked/control label swaps by group, 52 scored better and two tied, including the full complement. These assignments are dependent and do not give a randomization p-value. An artificial one-unit decrease on marked rows gave 99.99% improvement and a constant outcome gave zero error. These are software checks. No planned criterion set passed.

## When could this be known?

After scoring, I compared the annotation clock with the actual first pressure sample for each window. Assuming roles were known, the printed first two positive intervals put the third click before even the earliest tested window in **454/456** cases, by at least .207 s. Two timings could not be verified under that rule. Neither case was removed.

The control definition has a different clock. Its exclusion window closes at +2 s inclusive. In **all 456 comparisons** that is strictly *after* the first floor sample of the +2 to +4 s interval, and before the first sample in the +2.5 s sensitivity. Only 124 controls finished their full blocks before the call. The other 332 controls were later. This limits a real-time interpretation of the roster even though the regression's pressure predictors use history only. The original study explicitly used an offline design. A live evaluation would need an online onset detector and eligibility fixed from the past on new encounters.

## Replay

From this fork commit, Bash with Python 3.10+, NumPy and SciPy (tested 3.10.10, 2.2.6, 1.15.3). Set D to the external folder with s.csv and S06/ following the [parent input instructions](https://github.com/weals-theater/whales2human/blob/130b747a1ab199e72d84ac7af47fb5418a32c5a5/experiments/magnetic-twist/README.md). All 23 input digests, reader and matching code are checked. The programs use the same parent matcher. An [independent calculation](opc_pressure_check.py) checks the fitted accelerations by symmetry and the forecasts by augmented least squares. All reported outputs are aggregates.

```sh
set -eu
tmp=$(mktemp -d)
ref=130b747a1ab199e72d84ac7af47fb5418a32c5a5
git fetch --no-tags https://github.com/weals-theater/whales2human.git "$ref"
git -c core.autocrlf=false archive "$ref" experiments/magnetic-twist/score.py | tar -xf - -C "$tmp"
git -c core.autocrlf=false archive 3289430c3b0058be0a6d883a936d252bcb5b78f3 tools/s06.py experiments/heard-call.sha256 experiments/behaviour-labels/deployments.csv experiments/nose-axis/stays.csv | tar -xf - -C "$tmp"
python3 -E -B experiments/onset_curve.py "$tmp" "$D"
python3 -E -B experiments/onset_holdout.py "$tmp" "$D" primary
python3 -E -B experiments/onset_holdout.py "$tmp" "$D" controls
python3 -E -B experiments/opc_time.py "$tmp" "$D"
```

[Dominica Sperm Whale Project S19A](../SOURCES.md#s19a-retagged-deployment), retagged by Assayag, Gero, Paradise and Diamant, aab40e2, link only. [S06](https://doi.org/10.17632/msvscjgtfp.2), Jacobs et al., v2 CC BY 4.0. [Shared reader](../tools/s06.md), T-429 checksums and T-1632 attachment limits. No new animals or recordings. Groups limit known overlap but repeated animals, shared activity, noisy pressure, tag motion, onset offsets and uncertain callers remain. The result cannot establish whether a whale heard or responded to another.
