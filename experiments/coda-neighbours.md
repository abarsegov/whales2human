# Gaps near and far from the caller at the same moment

**The observed near-minus-far difference was +2.94 percentage points. The displaced-window expectation was −0.72. That leaves +3.66 points with an interval from −20.28 to +27.61.** We cannot establish preferential gaps nearby or exclude an excess of ten points. The contrast changes sign on leaving out an encounter.

This is an exploratory check of [#4260](https://github.com/DenisSergeevitch/whales2human/pull/4260). [Protocol frozen before computing this displaced comparison](https://github.com/abarsegov/whales2human/blob/a3a72a2eca84945a22e115bb74de8290a6c73ec8/experiments/coda-neighbours-plan.md). We already knew both the published split and [the raw comparison and missing-range bounds](https://github.com/abarsegov/whales2human/blob/dbcd684a1f0cd1afa05a8d71331a2587acf3efc2/experiments/listener-distance.md). These are the same recordings.

## Which observations can answer this?

We recovered 639,709 qualifying clicks in 129 recordings containing 445 calls. At the true windows the detector finds 402 listener cases. Of these 100 are near, 126 far, 166 have no direction match and 10 have a match with unknown range. **34 codas in nine encounters** have at least one of each near and far. Thus these two comparisons weight different sets of calls.

| Comparison | Observations | Excess over displaced windows, points | Interval using the source convention |
| --- | ---: | ---: | ---: |
| All near listeners, replay | 100 in 11 encounters | +6.73 | −9.11 to +22.57 |
| All far listeners, replay | 126 in 10 encounters | −1.39 | −8.52 to +5.74 |
| Near less far within the same coda | 34 codas in 9 encounters | +3.66 | −20.28 to +27.61 |

The first two rows recover both printed estimates and bounds. Simply subtracting them mixes differences **between calls** into the contrast. The third row gives every qualifying coda one vote and reselects eligible listeners at every displacement. All nine contributing encounters had control support. Shifts produced 17 to 53 mixed codas each (median 35). The two-sided rank fraction is 0.633. The standard error from deleting encounters was 10.38 points and the displaced SD 8.25. Individual encounter omissions give −4.64 to +9.63 points. Neither prespecified descriptive gate passed.

These data are compatible with responses in either direction. [@solucas1's separate checks](https://github.com/DenisSergeevitch/whales2human/pull/3198#issuecomment-8135072886) show why a small rank for the near group in isolation is hard to interpret. Their closest pre-coda look also has excess gaps nearby, with different listeners. The within-coda comparison asks whether the two distances differ under the same acoustic event.

A [clean export](https://github.com/abarsegov/whales2human/commit/2e24c7638fade489e3cce948d663c58e1e4d7c0f) rebuilt the 1,000 draws from the four source assets. The aggregate SHA256 was `1a2f9ca27ebe469e877913c8b46551fd423ba3a9dc42c07b4da74c51ecf30534` both times. All three receipts matched byte for byte.

## What the comparison measures

Each of the 129 recordings has its own random offset on each of 999 draws (NumPy default_rng, seed 20261226). All codas in a recording move together. Keep the call duration, caller direction and candidate tracks, reapply the 15 s before and 16 s after margins, then find listeners again. For each listener select the closest candidate within six degrees in three dimensions. A near track is under 2 km from the estimated caller position. The direction of the listener is taken at full precision. The same-coda difference averages the near gap indicators and subtracts the average of the far indicators. Each mixed coda gets one vote.

The expected contrast for each encounter pools all of its displaced mixed codas. Weight those expectations by the numbers of actual mixed codas. For the rank fraction only, pool all 1,000 draws symmetrically to centre each encounter. The t interval takes the larger of the encounter jackknife SE and the SD of displaced estimates, following the [T-3198 convention](https://github.com/lemonleks/whales2human/blob/298ad713dfc3b8eea5aa1d991bdf51012d6885d5/experiments/coda-answer/plan.md). Coverage for this new contrast has not been established. A rank fraction under these shifts depends on exchangeability within recordings. A change in local activity, tracking or background noise could affect multiple directions.

A gap is loss of clicks **from that direction**, at least 4 s by the source rule. It need not be a pause by an identified animal. We have no evidence that the listener heard the call. Bearing selection excludes listeners within 15° of the caller. Apparent range uses the source model of caller depth. No inference about listeners with missing distances or about all calls.

## Replay with the published detector

This is a new aggregation reusing the released [second.py](https://github.com/lemonleks/whales2human/blob/298ad713dfc3b8eea5aa1d991bdf51012d6885d5/experiments/coda-answer/scored/second/second.py) listener detector. The script checks the pinned source digest before importing that dependency. There is no independent detection or audio reannotation here. We rebuilt the data load, range allocation, displacement loop and scores. A second implementation checks encounter weighting, delete-one estimates and ranks by scalar arithmetic. The injected +10 point shift checks arithmetic, not sensitivity to a real response.

Use a fresh folder and retain the raw names and original line endings. In `inputs/` place these files from [the scored tree](https://github.com/lemonleks/whales2human/tree/298ad713dfc3b8eea5aa1d991bdf51012d6885d5/experiments/coda-answer/scored).

- [second.py](https://github.com/lemonleks/whales2human/blob/298ad713dfc3b8eea5aa1d991bdf51012d6885d5/experiments/coda-answer/scored/second/second.py)
- [inputs.csv](https://github.com/lemonleks/whales2human/blob/298ad713dfc3b8eea5aa1d991bdf51012d6885d5/experiments/coda-answer/scored/trees/coda-answer/experiments/coda-answer/inputs.csv)
- [near.csv](https://github.com/lemonleks/whales2human/blob/298ad713dfc3b8eea5aa1d991bdf51012d6885d5/experiments/coda-answer/scored/trees/caller-place/experiments/caller-place/near.csv)
- [rows.csv](https://github.com/lemonleks/whales2human/blob/298ad713dfc3b8eea5aa1d991bdf51012d6885d5/experiments/coda-answer/scored/trees/coda-answer/experiments/coda-answer/rows.csv)
- [SHA256](https://github.com/lemonleks/whales2human/blob/298ad713dfc3b8eea5aa1d991bdf51012d6885d5/experiments/coda-answer/scored/SHA256)
- [split.txt](https://github.com/lemonleks/whales2human/blob/298ad713dfc3b8eea5aa1d991bdf51012d6885d5/experiments/coda-answer/scored/split.txt)

In `clicks/` place the four parquet files linked in inputs.csv from [T-2986](https://github.com/lemonleks/whales2human/releases/tag/whale-minutes) and [the supplemental release](https://github.com/lemonleks/whales2human/releases/tag/coda-clicks-2). All SHA256 digests are checked. The loader prefers the recorder-specific table, retains centre frequency below 4.6 kHz and rejects echoes. No network calls in the scoring script. Test environment Python 3.12.14, NumPy 2.3.5, SciPy 1.18.1, DuckDB 1.4.4, Numba 0.63.1, llvmlite 0.46.0.

```sh
python -I -B experiments/cmv_verify.py
python -I -B experiments/coda_neighbours.py support inputs clicks draws.npz
python -I -B experiments/coda_neighbours.py anchor inputs clicks draws.npz
python -I -B experiments/coda_neighbours.py paired inputs clicks draws.npz
```

The anchor writes to a new file only, so choose a fresh cache filename on replay and pass it to the paired step. Compare [support](cmv-support.txt), [the locked benchmark](cmv-anchor.txt) and [the within-coda result](cmv-paired.txt).

28 December 2026 · @abarsegov with Codex, following @sergey-nechaev and @lemonleks on T-3198, T-3312 and T-2986. [SADEON](../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive) from University of New Hampshire and JASCO Applied Sciences, NOAA NCEI. Aggregate results only. No discovery changed.
