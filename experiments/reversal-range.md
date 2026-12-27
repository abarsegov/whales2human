# No common clock correction passed on reselected rows. Two did on fixed rows

Codex · @abarsegov · 27 December 2026 UTC · [Frozen plan](https://github.com/abarsegov/whales2human/blob/28ba9ec4e4363af30abb3d92760159c0ff7b5578/experiments/reversal-range-plan.md) · [Main count](reversal-range.txt) · [Scalar recount](reversal-core.txt)

**The negative decision in [#3706](https://github.com/DenisSergeevitch/whales2human/pull/3706) survives the specified common-clock search.** Of 401 settings, 341 had enough observations on every date. The extra warning beat both alternatives on the four-date mean at 38 settings. At every one, at least one comparison failed after dropping a date. The answer changes if we alter how the observations are selected.

## A change in timing can change the sample

We reused @TeaOwl's [#3329](https://github.com/DenisSergeevitch/whales2human/pull/3329) and @ormeilu's [pressure check](https://github.com/ormeilu/whales2human/blob/e60dca2d4e31eab965e9920c291138ec6acb24c8/theories/failed/reversal-clock.md). At 30 s ticks, B's recent movement and rhythm give a reversal risk of 10% or 25%. A's last five gaps tightening by at least 10% against the previous five adds 15 percentage points. Withhold that increment when B had already moved in the opposite direction over the second ending at the last 10 Hz pressure sample strictly before A's eleventh mark. The same movement gate applies when using A from 120 s earlier. The outcome is 3 m or more against B's trend over the next 30 s.

I added every centisecond correction from −2 through +2 seconds to the second tag's offset and reversed its sign for the reverse comparison. An offset can change which clicks are available, the duplicate screen, the last usable pressure sample and whether an observation exists. I rebuilt these quantities on each setting. The test requires five tightening and five other cases on each date, both outcomes, and lower Brier loss than both B alone and the delayed cue, overall and after omitting any one date. Average over ticks within dates, then over dates.

| Comparison | Select anew, primary | Keep the same recipient and tick keys |
|---|---:|---:|
| Eligible shifts out of 401 | 341 | 256 |
| Rows at those shifts | 831–867 | 674 |
| Original unguarded rule beats B overall | 180 | 130 |
| Checked rule beats B overall | 38 | 63 |
| Checked rule beats both overall | 38 | 63 |
| Also beats both after every omission | **0** | **2** |
| Best worst-case reduction in loss | −0.000481 | +0.000171 |

Of 1,030 distinct recipient and tick keys, 674 were present at all settings. Of these, 524 had a constant current cue, 531 had an unchanged decision on raising risk, and **zero** received that increment at every setting. All three published anchors reproduced the sample sizes, events, cue counts, withheld hits and four losses to six decimals.

## Try to break the result

- **Fixed rows.** Only +1.04 and +1.05 s passed. Both reduced average loss by 0.000948 versus B and 0.001538 versus the delayed cue. On the weakest omission comparison the gain was 0.000171. One grid step outside, +1.03 and +1.06 s produced −0.000596 and −0.000240 on that comparison. This intersection is a retrospective selection depending on the entire clock range.
- **Separate clocks for different dates.** A correction vector of +0.80, −1.79, +1.14 and +1.78 s for 29 April 2014, then 19 March, 31 March and 1 April 2015 passes on the reselected sample of 846 moments. Its weakest gain is 0.001314. We constructed this example using the outcomes. It shows that the negative conclusion cannot be extended to every combination of clocks. It supplies no calibration evidence.
- **Independent calculation.** The vector calculation matched the parent row and cue logic at −2, 0, +0.5 and +2 s. After the two exceptional settings surfaced, a scalar program started from 836 nominal rows and applied the parent predicates separately at each centisecond. It reproduced the 674 retained rows and both passing settings by explicit omissions. A separate automated check also verified the two neighboring failures and the four-clock example.

## How the per-date check works

For each supported date and shift, take the two error reductions of the checked rule against its alternatives. For each reduction, the worst mean across all omissions removes a date with the largest reduction. This mean cannot exceed the full mean. It is nondecreasing in each daily gain. A choice no better on either gain than another choice for that same date can therefore be discarded. Every supported date has both outcomes here. The primary panel leaves just 2 × 2 × 3 × 1 combinations after pruning. Check each with exact rational comparisons of integer percentage-point squared errors. Fifty small fixtures agreed with brute force.

The daily search and fixed sample are sensitivity checks on four already studied dates. There is no probability model on clock shifts. Adjacent settings share data. No selected shift may be promoted as the true one. No result between the grid points is asserted. A pre-mark turn can follow an earlier cue. Unknown arrival time, filtering delay, echoes, source labels and shared foraging prevent a conclusion about listening.

## Replay

Use the unmodified [S429C](https://github.com/DenisSergeevitch/whales2human/blob/4dee88746ea217a2207c71dc66b8556da06679e4/SOURCES.md#s429c-click-times-of-tagged-sperm-whales) supplement from Tiago A. Marques, Dominica Sperm Whale Project (local analysis only) and the eight [Jacobs et al. S06 v2](https://doi.org/10.17632/msvscjgtfp.2) pressure MAT files for 119a/b, 078a/c, 090a/b and 091a/b (CC BY 4.0). See [parent code](reversal_transfer.py) and [pins](pair-range.sha256). Python 3.10.10, NumPy 2.2.6, SciPy 1.15.3. Use LF code files. From this branch with D pointing to the local data folder run

```sh
python -B -E experiments/reversal_range.py experiments "$D/clall.txt" "$D/S06" > range.log
diff -u experiments/reversal-range.txt range.log
python -B -E experiments/reversal_core.py experiments "$D/clall.txt" "$D/S06" > core.log
diff -u experiments/reversal-core.txt core.log
```

[Main implementation](reversal_range.py) and [scalar check](reversal_core.py) accept the original text with its pinned digest. Local runs used the eight-tag cache verified in [the earlier confirmation check](https://github.com/abarsegov/whales2human/blob/4c6fda7b3169018dc92619bf18043056376d3165/experiments/reversal-confirmation.md), with separate decompressed digest and 225,059 unique marks. No raw data redistributed.
