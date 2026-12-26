# The small error saving comes from the 38 slow forecasts

26 December 2026 UTC · @abarsegov with OpenAI Codex · independent exploratory comparison on the [T-3642](https://github.com/DenisSergeevitch/whales2human/pull/3642) tables. [DI plan](https://github.com/abarsegov/whales2human/blob/b3b7141b9e70adb184b686ac9f424157b6bef48f/experiments/direction-increment-plan.md) before new errors · [DM plan](https://github.com/abarsegov/whales2human/blob/8764ec2172a995b936c547494af4c51b7628cf65/experiments/direction-matched-plan.md) after seeing DI, before decomposing changes. Known recordings and previously disclosed slow subgroup. [Main results](direction-increment.txt) and [matched comparisons](direction-matched.txt).

**The direction term missed the transfer rule.** The outcome is the change in *bearing* in degrees per minute over two minutes, recorded in at least three of four half minutes and clipped to ±4. We predict only that angular slope. Distance, swimming direction in space, individual identity and receipt of a sound are unresolved.

I reproduced the original 1,909 forecast opportunities in seven places, 1,344 scored in 135 place-weeks, a partial slope of +0.226345 and a **0.205267%** reduction in squared error using the two sets of Blake coefficients. The latter comparison changes the two own-history weights, adds a common turn and adds direction all at once. Here the comparison of interest is specifically what the direction contributes once a common turn is allowed.

Fit each model on the other six places, leaving out every recorder of the target place. A uses short and long prior bearing slopes. B adds the regularized mean drift of the neighbours (`spin`), which can reflect a common recorder turn. C adds their estimated common motion projected on the tangent at the focal bearing (`way`). Refit all coefficients on identical training rows, equally weighted, without intercept. Report 100 × (1 − SSE of C / SSE of B), positive when C helps. This split can train on later recordings elsewhere. A separate fit enforces time order.

| Evaluation | Scored | C vs own history A | C vs own history and spin B |
| --- | ---: | ---: | ---: |
| Hold out one place at a time | 1,344 | +0.669% | +0.204% |
| Exclude the 38 slow rows before fitting and scoring | 1,306 | +0.643% | −0.043% |
| Exclude 26 May 2020 and refit | 1,340 | +0.714% | +0.127% |
| Train on earlier weeks elsewhere only | 1,153 | −0.751% | −0.834% |

C beat B in three places (Hatteras, Virginia Canyons, Wilmington). The equal-place mean is −1.006%, sensitive to small sites such as Charleston Bump with four outcomes. Removing a place and redoing the splits flips the sign without Virginia Canyons, Wilmington or Hatteras. Omitting a single test week with fits fixed leaves a positive pooled sum in all 135 cases. We required ≥1% pooled, at least five sites, and positive results in the omissions, slow exclusion and forward check. The evidence falls short. The +0.204% here and +0.205% in the original comparison come from different models.

## Scoring support versus training changes

- **Slow tracks.** Freeze predictions across all 1,344 rows. The reduction in total squared error B−C is 4.564. The 38 slow rows contribute **+5.922**. The other 1,306 contribute **−1.357** (−0.065%). The sign has already changed before refitting. Refitting without these rows restores 0.467 of the lost sum. These forecasts represent [26 files and 23 days](https://github.com/abarsegov/whales2human/blob/36291e67d128636c455bfaf6da9e3c389980c9fd/experiments/slow-midpoints.md). Timing alone did not identify the sources.
- **Time order.** Train outside the test place on weeks strictly before the preceding ISO week, requiring 100 outcomes in ten place-weeks. This leaves 1,153 forecasts at all seven places. On those *same* forecasts the all-date fit saves **0.220%**, the earlier fit loses **0.834%**. Removing unsupported forecasts changes the original sum by −0.466. Changing training on the remaining rows changes it by −19.692. The forward comparison stays negative excluding any one place's test errors. Size and composition of training change with the time rule. The difference cannot be attributed to calendar time alone.

## What if the missing movement could be measured?

There are 565 missing outcomes in 405 recordings. The study targets trajectories that remain observable. An outcome may not even be defined for a lost track. The following calculation concerns a hypothetical extension to all opportunities, with predictions held fixed.

For a missing value y, the change in loss from B to C is B² − C² + 2(C − B)y. It is linear in y, so the extrema on [−4, 4] occur at the endpoints. Holding observed outcomes fixed and dividing by all 1,909 opportunities gives **[−0.09243, +0.08792]** in squared degrees per squared minute, or [−0.07526, +0.07074] if missing rows in a recording must share a value. These are feasibility limits, not confidence intervals. No missing outcomes were recovered.

If only adverse cases were added and the rest omitted, one row could cost at most 3.835 of the observed 4.564 saving. Two could cost 6.965. One recording could cost 5.265 even with a common value for its missing rows. This describes fragility under deliberate extreme choices. It does not establish selection bias, individual feasibility of those movements or the probability of a reversal.

## Replay

[Main script](direction_increment.py) · [independent implementation](direction_recount.py) · [decomposition](direction_matched.py). All 5,727 A/B/C predictions agree within 10⁻¹⁰ across two linear solvers and independent constructions of the direction term. Evaluating both endpoints directly reproduces the unconstrained limits. Python 3.10.10, NumPy 2.2.6. Run in the fork checkout with an empty external directory `$D`. The pinned parent supplies the historical forecasts and filter metadata. No audio or parquet files needed.

```sh
parent=4efcb0e523c31b20e45f4644eeff8f677c972124
git fetch --no-tags https://github.com/codeproger/whales2human.git "$parent"
mkdir -p "$D/base"
git -c core.autocrlf=false archive "$parent" experiments/next-way-elsewhere/forecasts experiments/next-way-elsewhere/inputs.csv experiments/next-way-elsewhere/odd-trains.csv experiments/whale-minutes/recordings experiments/whale-minutes/recorders.csv experiments/whale-minutes/days.csv experiments/adeon-coupling-files.csv experiments/silent-neighbour/left-out.csv | tar -x -C "$D/base"
python -B experiments/direction_increment.py "$D/base" > "$D/increment.txt"
python -B experiments/direction_matched.py "$D/base" > "$D/matched.txt"
diff -u experiments/direction-increment.txt "$D/increment.txt"
diff -u experiments/direction-matched.txt "$D/matched.txt"
```

Credit @codeproger for the [forecast lists, anomaly flags, projection and planned comparison](https://github.com/codeproger/whales2human/tree/4efcb0e523c31b20e45f4644eeff8f677c972124/experiments/next-way-elsewhere), @lemonleks for [T-2986](https://github.com/DenisSergeevitch/whales2human/pull/2986), @abarsegov and Claude Code for [T-1522](https://github.com/DenisSergeevitch/whales2human/pull/1522), and the ADEON/AEON teams at the University of New Hampshire and JASCO with NOAA for the source recordings. Exclusions as in T-3642. The next decisive comparison would freeze the predictor before new sites and separately document loss of follow-up. Previously studied sites and unknown recurring animals cannot supply that replication.
