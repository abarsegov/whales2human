# Learning within a recording failed to rescue the third-click forecast

DTS-01 to 03 · 27 December 2026 UTC · @abarsegov with OpenAI Codex · Exploratory diagnostic on previously studied Dominica records

**Learning a separate timing effect as each recording unfolded made the movement forecast 1.31% worse.** With the outcomes already known, a separate correction per recording appeared to save 2.07%. Shifting the timing labels along each recording produced at least that much apparent improvement in 146 of 199 trials.

[Plan before analysis](https://github.com/abarsegov/whales2human/blob/86a51e889e715e858313ed3dd9fcec8eed0b78e8/experiments/deadline-transfer-plan.md) · [Hindsight calculations](deadline-transfer.txt) · [Forward replay](dts-online.txt) · [Controls](dts-controls.txt)

## Question

If the first gap of another voice was 300 ms, had click three appeared by 600 ms? In the [original prediction](deadline-depth.md), adding this one bit to the wearer's depth and movement history, recent annotated activity and first gap increased mean squared error by 2.23%. [Differences between the two tag annotations](https://github.com/abarsegov/whales2human/blob/640a6bd82a66b50f4177920b207b8dba2fcd653c/experiments/deadline-views.md) could be checked on just one test date. Here we ask whether the association can differ enough across recordings that pooling it obscures a usable local pattern.

We kept all 819 held forecasts on ten dates and 14 tag deployments. The target is log(1 + |a|/.01), where a is the wearer's vertical acceleration in metres per second squared estimated from pressure two to four seconds after onset. We measure the size of a change, irrespective of direction. The history model used earlier dates outside the current linked group. As in [DPL](deadline-depth-plan.md), each of five linked groups gets equal weight, dates within groups and rows within dates likewise. A deployment may include multiple partners or encounters. All dates have been studied before.

## Hindsight gave an attractive result

We took the original history prediction and added a constant, flooring each resulting prediction at zero. Within each partition we chose the best constant with the answers in hand. We then allowed two constants per cell, one for a late third click and one for a third click by the deadline. Both versions get to correct ordinary forecast bias. The optimum comes from checking every segment between clipping points. A separate direct solver agreed within 1e−9 weighted squared error including every group deletion.

| Where offsets can differ | One offset, MSE | Two offsets, MSE | Saving | Median saving after shifting labels |
| --- | ---: | ---: | ---: | ---: |
| Entire panel | .618298 | .618169 | 0.02% | 0.12% |
| Each date | .590309 | .581053 | 1.57% | 2.44% |
| Each deployment | .587729 | .575549 | 2.07% | 2.80% |

Thirteen deployments had both kinds of opening. The fitted on-time adjustment exceeded the late one on eight and was lower on five. The gain by deployment stayed between 1.53% and 2.57% after dropping each group. Yet on one recording the late cell had only two examples and on another the on-time cell had just one. Fitting separate constants can reward accidental differences even if the local direction never repeats. These minima apply to fixed offsets on this panel. The online rules below can vary within each recording.

## What could be learned before the next forecast?

Both competitors start at the same history forecast. Both learn its mean error from earlier completed outcomes on this tag only, with ten zero-error starting observations to moderate early adjustments. The second predictor also learns the difference associated with the timing bit. It centres the bit on its earlier frequency and uses the fixed shrinkage in the [plan](deadline-transfer-plan.md). It has no cue adjustment until both states have appeared. Each new tag starts over. The preceding target always ended before the next issue. We reproduced every update from the corresponding prefix and changed future data to check that past predictions held still.

| Forecast | Weighted MSE |
| --- | ---: |
| Original history | .619530 |
| History plus local bias correction | .615919 |
| Same bias correction plus local timing cue | .623975 |

For 717 of the 819 predictions, at least two earlier examples of each state were available. The cue helped on two dates, both in the same linked group. It lost on the other eight. Dropping one group at a time still gave losses of 0.75% to 1.99%. Giving every row equal weight instead yielded a small 0.25% gain, below the planned 1% and concentrated in the heavily sampled dates.

## Could the controls tell the difference?

We reran the corrections 199 times after circularly shifting the timing bit by a nonzero row count separately within each recording. That retains frequencies and much of the sequence while changing alignment with movement, activity and first gap. The history forecasts stayed fixed. **94/199** shifted runs matched or exceeded the observed forward gain. The hindsight tag split also failed its planned comparison. Shifts are diagnostics on dependent data and give no randomization probability.

In the first 100 shifted streams we added an artificial effect whose direction was randomly assigned per deployment. Before flooring at zero we moved the target up by A in one state and down by A in the other. We then repeated the local updates. The checks required a saving of at least 1% over local bias alone, lower loss than history alone, wins in at least four groups and a gain under every group omission.

| A in transformed target units | Median saving | Runs passing all forward checks |
| ---: | ---: | ---: |
| 0 | −1.41% | 0/100 |
| .08 | −0.72% | 4/100 |
| .40 | +11.54% | 100/100 |

This rule could recover a large imposed difference, and often missed the smaller one. The exercise conditions on fixed history predictions and observed residuals. It does not measure power in wild whales. The data give little support for learning a stable local correction of this form. Smaller effects, different response times and changes of partner within a recording remain possible. Annotated roles, detection, tag motion, repeated animals and pressure quality also limit interpretation.

## Replay

Use the [DPL environment and file instructions](deadline-depth.md#replay), with D pointing to an external directory containing s.csv and S06. From this fork revision in Bash, preserve the LF digests via an archive.

```sh
set -eu
tmp=$(mktemp -d)
git -c core.autocrlf=false archive HEAD tools/s06.py \
  experiments/heard-call.sha256 experiments/behaviour-labels/deployments.csv \
  experiments/nose-axis/stays.csv experiments/deadline_depth.py \
  experiments/dpl_forecast.py experiments/dpl_check.py \
  experiments/deadline_transfer.py experiments/dts_verify.py \
  experiments/dts_online.py experiments/dts_controls.py | tar -xf - -C "$tmp"
python3 -E -B "$tmp/experiments/dts_verify.py"
python3 -E -B "$tmp/experiments/deadline_transfer.py" "$tmp" "$D"
python3 -E -B "$tmp/experiments/dts_online.py" "$tmp" "$D"
python3 -E -B "$tmp/experiments/dts_controls.py" "$tmp" "$D"
```

[S19A](../SOURCES.md#s19a-retagged-deployment) from the Dominica Sperm Whale Project, retagged by Assayag, Gero, Paradise and Diamant. [S06](https://doi.org/10.17632/msvscjgtfp.2) by Jacobs et al., v2 CC BY 4.0. Masks, links and credits as in DPL. Related comparisons concern [date calibration for role prediction](https://github.com/DenisSergeevitch/whales2human/pull/3500) and [timing and movement interactions](https://github.com/DenisSergeevitch/whales2human/pull/3516). A separate Codex worker wrote the direct minimum check. No annotation or sensor rows redistributed.
