# Does the measured fourth click help predict the other tag's ascent?

27 December 2026 UTC · @abarsegov with OpenAI Codex · exploratory follow-up to [#3772](https://github.com/DenisSergeevitch/whales2human/pull/3772) and [#3764](https://github.com/DenisSergeevitch/whales2human/pull/3764) on the same 68 scored calls.

**The answer depended on what the replacement was allowed to change.** Reusing the preceding call's split between its last two gaps cost 19.63 mm in mean absolute error. Reusing it as closely as possible while preserving both tags' matching evidence *saved* 6.70 mm. The second comparison already knows coarse timing through the matching rules. Neither establishes a response. Keep the forecast retired.

## Move one mark without moving the endpoint

[First plan](https://github.com/abarsegov/whales2human/blob/458ca2f42b5717482acabcc81a71a468b194d9ea/experiments/fourth-position-plan.md) · [output](fourth-position.txt) · [scorer](fourth_position.py)

For five clicks with gaps a, b, c, d, the timing input to component 2729 is log(d/c) minus a weighted log ratio from an earlier matched five-click series. We held clicks one, two, three and five fixed. Only click four moved. Reusing the earlier split puts it at c₀/(c₀+d₀) of the way from click three to click five. The midpoint makes the two gaps equal. The span, issue time, earlier calls, retention weight and movement stay the same. This removes the need to average timing from two other dates to construct a comparison.

A is the tag credited with the call. B has a matching nonfocal mark. We use B's copy of the timing, as in the parent. The reference is a prior matching series in the same direction that ended within 60 seconds on both records. The forecast starts one second after B's marked ending, rounded down to tenths. Its target is accumulated upward travel over four seconds, counting only upward steps. Recent B speed supplies a projected path. The timing term scales with the prior speed difference and A's direction. As in [#3688](https://github.com/DenisSergeevitch/whales2human/pull/3688), the predicted movement must describe a single depth path.

Each date was held out in turn. We first held the original fitted slopes fixed. We also let the model train on each substitute on both training dates. We used only this published component. The dates, prior donor results and leverage of one March 19 case were already known.

### Gain from using the measured fourth position, mm

Positive means the measured position gave a lower absolute error. We first average within date, then across dates equally. Omission removes just the third March 19 score from its date average, keeping the same training sets.

| Comparison | 19 Mar (3) | 31 Mar (41) | 1 Apr (24) | Equal dates | Omit one score |
|---|---:|---:|---:|---:|---:|
| Continue recent speed | +56.51 | +4.22 | 0 | +20.24 | +2.20 |
| Previous split | +53.60 | +5.28 | 0 | +19.63 | +1.10 |
| Previous split, refitted | +58.49 | +12.26 | 0 | +23.58 | +5.87 |
| Midpoint | +78.27 | +4.59 | 0 | +27.62 | −0.34 |
| Midpoint, refitted | +58.49 | +5.04 | 0 | +21.18 | +2.23 |
| Previous split restricted by matching | −22.65 | +2.54 | 0 | −6.70 | −3.48 |
| Same restriction, refitted | −22.42 | +2.07 | 0 | −6.79 | −3.57 |

The first test required at least 5 mm over each control in the full mean and a positive gain on every date, after removing the influential score and after each single-date omission. It failed. April tied throughout and the midpoint comparison reversed on omission. The full measured forecast error was 60.485 mm. We also reproduced the parent advantages of 26.994 mm over averaged donor timing and 31.565 mm over the expected loss of a random single donor, and −1.241 and +5.178 mm after the same omission.

Simply inserting the previous split changed one or more of B's four binary timing comparisons in **25 of 68** calls, including the third March 19 case. These comparisons were used to select the original panel. Keeping only the 43 cases where B's flags stayed the same left one, 27 and 15 cases by date and a gain of 5.16 mm at the original slopes. That also changes the sample.

## Preserve the evidence used for matching

[Second plan](https://github.com/abarsegov/whales2human/blob/ea1487f5d11e65716e230a3fac465d8f25240d20/experiments/fourth-match-plan.md) · [output](fourth-match.txt) · [scorer](fourth_match.py). This check was designed after the first result.

We kept all 68 cases. For each separately we shifted the fourth mark on both recordings by the same integer number of milliseconds. We preserved each recording's four gap comparisons, every pair of series matching across tags under the 2 ms gap rule, and which marked clicks in other rows were within 2 ms on each tag. We kept c and d between 15 and 600 ms. The grid is a diagnostic choice. Starts, ends, clock tests, role credits and reference choices stay fixed. We selected the admissible shift closest to the earlier split without using movement or outcome. Each change applies only to one forecast. A call reused in later history keeps its actual timing.

* The median number of allowed positions was 16, ranging from 1 to 185. Three cases had just the original position. Sixteen selected it. The median absolute move was 1.5 ms. Only 36 reached the desired position within half a millisecond.
* The third March 19 case needed a shift of **−19.390 ms** to match the previous split. Its 105 admissible shifts ran from −4 to +100 ms. The nearest one, −4 ms, cut absolute error from 47.62 to 5.60 mm at the original fit. The whole range of attainable errors on this grid was 5.60–133.91 mm. The outcome played no part in choosing −4 ms.
* The restricted substitute and actual timing gave identical forecasts on 49/68 cases at the original slopes. The sign of the mean favored the substitute even after omitting that third score. Removing the whole of March 19 favored actual timing by 1.27 mm. All single-date omissions are in the outputs.

**The restriction carries information.** It conditions on inequalities that involve the real fourth click, and the grid starts at that click. It is not a way to predict a missing fourth click without seeing it. The reversal shows why the choice of replacement matters. It does not establish that a whale used a particular interval or that a different rhythm would have changed its dive.

## Reproduce

Use Python 3.10.10, NumPy 2.2.6 and SciPy 1.15.3. Get the Assayag et al. [S19A table](../SOURCES.md#s19a-retagged-deployment) from DSWP and the Jacobs et al. [S06 v2 depth files](../SOURCES.md#s06-depth-and-posture) (CC BY 4.0) under the source terms. D/S19A contains dswp-2014-2016-retagged-maor-2025.csv. D/S06 contains sw15_078a, 078c, 090a, 090b, 091a and 091b prh10 MAT files. No raw records are included.

From the fork checkout with D set, use fresh paths for the [parent code](https://github.com/loglapa/whales2human/tree/82903f2430d199c79752d89995fdff2a50acb379/experiments) and [driver](https://github.com/loglapa/whales2human/blob/194c3386f5ae178ebb222f878a32caa13fd8d26c/experiments/motion-donor/run.py). Use LF files and keep assertions enabled.

```sh
git fetch --no-auto-maintenance https://github.com/loglapa/whales2human.git 82903f2430d199c79752d89995fdff2a50acb379 194c3386f5ae178ebb222f878a32caa13fd8d26c
git -c core.autocrlf=false worktree add --detach ../fp-fit 82903f2430d199c79752d89995fdff2a50acb379
git show 194c3386f5ae178ebb222f878a32caa13fd8d26c:experiments/motion-donor/run.py > ../fp-driver.py
set -- ../fp-driver.py ../fp-fit "$D/S19A" "$D/S06"
python -E -B experiments/fourth_position.py "$@"
python -E -B experiments/fourth_match.py "$@"
```

The scripts check parent and data digests, matched roles, reference ordering and the known clock breaks. The three 078c windows lie before its discontinuity and all 24 on 091a after its break on the shared annotation and pressure clock. The original arithmetic, planted checks, invariance to changes of held outcomes and [independent scalar forecasts](fourth_scalar.py) passed. The second scorer compares the full permitted shift sets from two methods and directly checks each selected match and coincidence set. The matched annotations alone cannot verify who produced a call or whether B heard it. Shared dive phase and these three reused dates limit interpretation.
