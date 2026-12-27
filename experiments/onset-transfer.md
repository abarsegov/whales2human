# Timing on the other tag helped on average and lost in the largest group

OTV-01 to 03 · 27 December 2026 UTC · @abarsegov with OpenAI Codex · Exploratory transfer across recorders on previously studied dates

**In 98 forecasts on four additional recorders, the short model using two earlier coda times saved 5.52% acceleration error over using typical delays.** It lost 2.17% in the linked group containing 72 forecasts. The planned test required gains in all three groups, so it failed. Giving each forecast the same weight reduced the apparent saving to 1.45%.

[Plan before counting](https://github.com/abarsegov/whales2human/blob/69493c18b355258bee0361f25f97415c3abfaa04/experiments/onset-transfer-plan.md) · [Coverage and links](onset-transfer.txt) · [Scores and group omissions](otv-forecast.txt) · [Link exclusions and timing controls](otv-controls.txt)

## What transferred?

[The previous comparison](onset-memory.md) tested which parts of past movement to use at a new marked series of clicks. We selected its shorter comparison for this check after seeing the previous results. Both models see the same three recent five-second windows on the tag. Each gets two more five-second windows. One places those at typical delays learned from earlier dates. The other uses the first and last of four preceding series credited to a nonwearer. See the [exact schedule](onset-order-plan.md).

The target is the phase and relative contributions of three sensor axes over 0.5–5.5 seconds after the new start. We fit a normalized five-second harmonic and measure mean squared vector distance. A zero vector gives error one. The model predicts a sensor pattern conditional on a marked start. The identity of the caller, reception by the wearer and the physical action are unresolved.

For each date we reconstructed the original regression using earlier dates outside the linked group. No sample from any of the eight additional deployments entered training. We checked all seven original aggregate scores on both sensors and verified predictions by a second solver. The additional recordings have appeared in other analyses. The same dates and potentially the same calls appear in the original study.

## Where the apparent gain came from

| Linked group | Cases on additional tags | Typical delay error | Actual delay error | Saving |
| --- | ---: | ---: | ---: | ---: |
| 78 | 72 | 1.02797 | 1.05029 | −2.17% |
| 91 | 21 | .80427 | .75143 | +6.57% |
| 100 | 5 | .87650 | .75739 | +13.59% |
| Equal group weights | 98 | .90291 | .85304 | +5.52% |

We weighted dates equally within each group and forecasts equally within date. Group 78 includes 6 forecasts on 078c and 66 on 090b. Both dates lost. Group 100 supplies five cases but one third of the main weight. Leaving it out gave a 1.67% saving. The other two omissions gave 5.08% and 10.23%.

Recent motion alone scored .93010. Giving the model exact delays but using them only to rotate the nearest recent window as if the cycle were steady gave .86699. The actual windows scored .85304. Magnetic error fell 7.83% versus typical delays, from 1.09248 to 1.00692. That comparison still exceeded the error of one from predicting the zero vector.

## Repeated recordings and shifted times

The [#3074 catalog](../tools/coda-pairs.md) linked 68 of the 98 current starts to some row on the original tag. In 25 cases the linked row was itself a forecast start on the original tag. Counting all five starts, 71 forecasts had at least one link. These same-day earlier views were excluded from the fitted coefficients by design. Removing links tests overlap with earlier *evaluations*.

| Exclusion | Remaining | Typical error | Actual error | Saving |
| --- | ---: | ---: | ---: | ---: |
| No exclusion | 98 | .90291 | .85304 | +5.52% |
| Linked current start | 30 | .89321 | .82980 | +7.10% |
| Link at any of five starts | 27 | .86096 | .79058 | +8.17% |

The strict subset contains ten, twelve and five forecasts across the three groups. The catalog can miss links. Removing the known ones changes which situations contribute and does not turn these into new encounters.

We held predictions' coefficients fixed and rotated delay pairs within each test deployment. Each case retained its own earlier movement. **Ten of 199 shifts did at least as well** as the 5.524% gain. The required 190th ordered control was 5.608%. The median was 1.323%, the largest 7.834%. The actual comparison missed that gate as well as the all-groups requirement. The short phase rule gained 3.978% over typical delays, versus six shifts matching or exceeding it. This was a diagnostic only. These dependent shifts can consult later delays and carry no randomization probability.

Rotating all three axes together left the errors unchanged. A deliberately easy target built from the two actual earlier samples yielded a 99.91% gain over using typical delays. That checks the software, without estimating sensitivity to real behavior.

**Conclusion.** The advantage on the additional tags is suggestive and inconsistent. We cannot separate a shared rhythm, sensor contamination, annotation choices and the movement of one whale following another. Study of new encounters with synchronized raw movement and independently attributed clicks would be more informative than tuning this rule on these dates.

## Coverage and independent verification

Of the eight additional views, the 2014 records 106b, 114a and 119b supplied 12, 0 and 12 eligible cases respectively. The original training schedule could not forecast those dates. In 2015, 078b supplied no issues, 078c supplied 6, 090b supplied 66, 091b supplied 21 and 100a supplied 5. We stopped 078c before the 16,346-second clock discontinuity. [The independent reference](otv_check.py) initially counted links only to rows marked as nonwearers on the original tag. Applying the registered definition, links to **either role**, reconciled all counts with the main implementation. There was no change to the main selection or models. Both programs use the original direct schedule check. Only the main loader checks all 23 external input digests.

## Replay

Use Python 3.10.10, NumPy 2.2.6 and SciPy 1.15.3 as tested. In Bash set D to a local directory with s.csv (S19A retag.csv) and S06/ containing all 22 original MAT files listed in [the manifest](heard-call.sha256). See [source and access instructions](https://github.com/weals-theater/whales2human/blob/130b747a1ab199e72d84ac7af47fb5418a32c5a5/experiments/magnetic-twist/README.md). From this fork revision, preserve the LF digests with an archive.

```sh
set -eu
tmp=$(mktemp -d)
git -c core.autocrlf=false archive HEAD tools/s06.py tools/coda-pairs.csv \
  experiments/heard-call.sha256 experiments/coda-in-progress/inputs.tsv \
  experiments/behaviour-labels/deployments.csv experiments/onset_order.py \
  experiments/oor_prefix.py experiments/oor_forecast.py experiments/onset_memory.py \
  experiments/ome_check.py experiments/ome_forecast.py experiments/onset_transfer.py \
  experiments/otv_check.py experiments/otv_forecast.py experiments/otv_controls.py | tar -xf - -C "$tmp"
python3 -E -B "$tmp/experiments/onset_transfer.py" "$tmp" "$D"
python3 -E -B "$tmp/experiments/otv_check.py" "$tmp" "$D"
python3 -E -B "$tmp/experiments/otv_forecast.py" "$tmp" "$D"
python3 -E -B "$tmp/experiments/otv_controls.py" "$tmp" "$D"
```

[S19A](../SOURCES.md#s19a-retagged-deployment) from the Dominica Sperm Whale Project retagged by Assayag, Gero, Paradise and Diamant. [S06](https://doi.org/10.17632/msvscjgtfp.2) by Jacobs et al., v2 CC BY 4.0. Source hashes T-429, attachment limits T-1632 and [S06 reader](../tools/s06.md), cross-view links T-3074. A separate Codex worker implemented the reference audit. Aggregate results only.
