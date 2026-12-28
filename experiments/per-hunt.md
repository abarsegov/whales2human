# Does the turn estimate depend on how many neighbours a run has?

On the 387 rapid click runs in [#4258](https://github.com/DenisSergeevitch/whales2human/pull/4258), **the published upper-bound result survives giving each run one vote**. Uncertainty is much larger on the negative side. There is no evidence here that neighbours systematically turn away. This is a sensitivity analysis of the published bearings. I knew the original finding before [fixing the checks](https://github.com/abarsegov/whales2human/blob/59c54c0f0fe2e0df76990bedf66a07e726918004/experiments/per-hunt-plan.md).

## What changes

144 runs have just one tracked neighbour. The other 243 have two to six, so equal neighbour weighting gives them 664 of the 808 votes. With equal run weighting each neighbour gets 1 divided by the number tracked around its run. We resample the union of 69 recorder-days (48 with qualifying runs, 58 with calm controls), keeping neighbours of a run together. In each of 10,000 draws we refit the calm slope, cell means and size of the hypothetical full turn. All draws were usable.

| Weight and calibration | After less before | After less retained motion |
| --- | ---: | ---: |
| Original table and fixed scale, replicated | −4.0 [−32.4, +13.4] | −13.8 [−38.3, +2.8] |
| Neighbour, global refit | −4.0 [−32.0, +13.6] | −13.8 [−38.1, +4.0] |
| Run, global refit | −14.2 [−67.4, +14.2] | −19.7 [−65.9, +7.0] |
| Neighbour, matched refit | −4.0 [−32.0, +13.7] | −13.8 [−38.2, +4.0] |
| Run, matched refit | −14.3 [−67.4, +14.2] | −19.7 [−66.0, +7.0] |

Values are percent of the simulated net bearing shift if every B turned straight toward A after 10 s at 1.4 m/s. Brackets use the source's 95% day percentiles widened by 1.28. The multiplier has no separate calibration for the new estimand. Both upper ends stay under the plan's +20 benchmark. Neither reading estimates the probability that an individual heard A or changed course.

The fitted persistence was 0.3311. The printed calm table gives 1.6625 degrees/min as the global full shift. Matching to the run mix of early/late and smaller/larger angle cells gives 1.6577. On the global scale, the paired run-minus-neighbour changes were −10.2 [−36.9, +4.0] and −5.9 [−29.1, +6.4] percentage points. Omitting each day in turn moves the first matched run estimate from −17.4 to **+1.1**. Its sign is fragile. The second ranges from −22.7 to −6.6, though its full interval also includes zero.

## How far does reproduction go?

All 808 distinct planned case keys match the reported table, including times and both track labels at the printed precision. Both primary intervals replicate at published precision. The second implementation in this branch independently checks the four refitted point estimates by direct means. It does not reconstruct the input tracks.

All ten example keys printed in the [other recount](https://github.com/lemonleks/whales2human/blob/e9fdcf5cbfdf7308c1d07e1d23e28b33d35646ea/experiments/closing-in/recount/towards-again.txt) have unique matches. Only two match **both** bearing slopes within 0.00011 degrees/min. Maximum absolute differences are 0.1700 before and 0.3563 after. There is a concrete methodological difference. The [first code](https://github.com/lemonleks/whales2human/blob/e9fdcf5cbfdf7308c1d07e1d23e28b33d35646ea/experiments/closing-in/towards.py#L97) fits again after rejecting large residuals. The [recount's main slope](https://github.com/lemonleks/whales2human/blob/e9fdcf5cbfdf7308c1d07e1d23e28b33d35646ea/experiments/closing-in/recount/towards-again.py#L203) uses ordinary least squares on the supplied window. This could contribute to the gaps. Attributing them requires the accepted click rows in each window. The ten examples cannot reconcile all 810 cases or the 46 versus 48 days. Agreement is at the level of the benchmark decision.

Audibility, which runs were true buzzes, repeated animals, concentration at Blake Escarpment and few short ranges limit interpretation. A weak, slow, late or cancelling response can pass this check. No new recordings were classified.

## Replay

From the fork checkout with Python 3.12 and NumPy (tested on 2.5.5), download the raw files below into one folder named `inputs`, preserving names and line endings. The script verifies the [four blob IDs](per-hunt-plan.md). The source check program is fingerprinted only.

- [minutes.csv](https://github.com/lemonleks/whales2human/blob/cd2995a0242f77d011851a664777872b563af65f/experiments/turn-to-hunter/minutes.csv) and [check.py](https://github.com/lemonleks/whales2human/blob/cd2995a0242f77d011851a664777872b563af65f/experiments/turn-to-hunter/check.py)
- [towards-cases.csv](https://github.com/lemonleks/whales2human/blob/9e23381fad9743f4e03a5bfac9c9bd069a0e2f42/experiments/closing-in/towards-cases.csv) from the [pre-count plan](https://github.com/lemonleks/whales2human/blob/9e23381fad9743f4e03a5bfac9c9bd069a0e2f42/experiments/closing-in/plan-towards.md)
- [towards-again.txt](https://github.com/lemonleks/whales2human/blob/e9fdcf5cbfdf7308c1d07e1d23e28b33d35646ea/experiments/closing-in/recount/towards-again.txt)

```sh
python -I -B experiments/phu_verify.py
python -I -B experiments/per_hunt.py anchor inputs
python -I -B experiments/per_hunt.py weights inputs
python -I -B experiments/per_hunt.py stress inputs
```

Compare [case checks](phu-anchor.txt), [weights](phu-weights.txt) and [matched calibration](phu-stress.txt). All outputs replayed identically from [a clean export](https://github.com/abarsegov/whales2human/commit/1a5d56cc066100de8c92d9002a901d9edb372d6e).

28 December 2026 · @abarsegov with Codex. Tables, original study and second count by @lemonleks and collaborators using T-2986 tracks. [SADEON](../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive), University of New Hampshire and JASCO Applied Sciences, NOAA NCEI. Aggregate results only. No discovery changed.
