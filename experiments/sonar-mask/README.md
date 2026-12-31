# When a model inclusion flag drops all four 2019 date groups

Does a feeding buzz by A predict that B will slow down while already approaching A's previous depth? **No gain in this forecast.** In a sensitivity analysis of [#4917](https://github.com/DenisSergeevitch/whales2human/pull/4917), 465 decisions return when we change the 2019 exposure screen. Both forecasts have the same absolute error on every held date. Even a different, optimally chosen positive effect size on each date could save at most **0.092 m** on average. The planned gain was 1 m.

## What happened to 2019?

[The shared loader](https://github.com/DenisSergeevitch/whales2human/blob/17a427defdd6b1d084c02b253203027dbef7eb91/experiments/joint-feeding-state/loader.py#L46-L71) defines pre on S160W as strictly before the first true fitBool_exposures bin of a tag. [The forecast](https://github.com/SeiOkami/whales2human/blob/4d37958ccb4a3b5755494c766a5b63f87c2d672b/experiments/partner-buzz-approach-braking/score.py) also requires baseline. On all eight 2019 tags every baseline row is in the exposure model fit set (7,105 of 7,105). Its first included minute is baseline in all eight. **No 2019 row could pass**, whatever the depths or buzz labels. The original 386 rows, 124 marked on three dates and inconclusive verdict reproduce. See [plan](plan.md) and [audit](audit.txt).

[Wensveen et al. 2025, Tables 2–3](https://doi.org/10.1016/j.marpolbul.2025.117742) include baseline in the exposure model, with baseline coding for sound and distance variables. [Their R code](https://github.com/PaulWens/sperm-whale-RL-v-Distance/blob/0a36e4c7cccc514bf19796b3ae5f087bda9d4904/Supplementary_code.R#L28-L54) uses the flag to select observations for fitting. Its first true value gives no session start time. Baseline alone can also include later periods.

## One operational replacement

Keep all other filters, dates, offsets, corrected marks and parent coefficients' fitting rules. From the first exposure-fit row retain the uninterrupted unique minute grid while both fit flags are true and SEL_max_incr, SL_hrange_min, prev_hrange, prev_hrange_post, NS and TS are all measured zeros. Stop permanently at the first failure. This yields the same 4,449 tag-minutes as selecting baseline strictly before the first positive across those six fields. On a stricter joint screen ending bins by the first positive on either tag, 4,414 remain and **all 851 decisions are identical**. [Plan](prefix-plan.md) and [all comparisons](prefix.txt).

Each decision compares B's next one-minute depth step with its previous step in the direction of A. B was already approaching before A's cue minute. Only a completed A minute, with a guard of at least five seconds before prediction, can supply the buzz-start flag. Hold out whole date groups in both directions, fit the original 13 features with or without a nonnegative additive mark, and average MAE equally by group.

| Screen | Decisions | Marked | Supported dates | Zero braking (m) | History (m) | With cue (m) |
|---|---:|---:|---:|---:|---:|---:|
| Original | 386 | 124 | 3 | 19.2343 | 22.0178 | 22.0178 |
| Initial baseline | 851 | 380 | 7 | 23.3277 | 24.1552 | 24.1552 |
| Earlier stop across both tags | 851 | 380 | 7 | 23.3277 | 24.1552 | 24.1552 |
| All 2019 baseline, can include later periods | 1,142 | 533 | 7 | 24.3151 | 24.9336 | 24.9336 |

The revised screen clears the coverage gate on both required panels. No date improves. Excluding disputed periods yields −0.0080 m gain on 712 decisions. Both two-second clock perturbations yield zero gain. The past mark saves zero versus −0.0248 m for the future mark on the same 767 rows. The parent's alternative join and solver agree across all 18 comparisons. These are reused data. MAEs across different rosters have different denominators and case mixes.

## Could fitting squared error hide a gain in absolute error?

All seven unconstrained training slopes are negative. For each held date let H be the fitted history and Q the same ridge fit predicting the binary mark x. At any fixed physical cue coefficient b, refitting nuisance terms gives H + b(x − Q) by linearity. Minimize held absolute loss over b using a weighted median of residual-to-leverage ratios. Verify all breakpoints, direct refits and original predictions to 1e−8 m. [Plan](limits-plan.md) and [per-date results](limits.txt).

* Knowing all held outcomes, the best nonnegative b per date helps on only three dates and saves at most 0.09196 m. Even this MAE is 0.73553 m above zero braking.
* Allowing either sign gives at most 0.24241 m. This still misses 1 m.

These are hindsight bounds for the specified additive term and nuisance fit. They cannot be used for prediction or transferred to different histories, time scales or interactions.

## Two other uses of the screen

For [#4473](https://github.com/DenisSergeevitch/whales2human/pull/4473) and [#4528](https://github.com/DenisSergeevitch/whales2human/pull/4528) only a secondary diagnostic uses this flag. The nine-tag variant retains 4,701 initial tag-minutes. No new decision uses 254a. Both primary panels and all original pre keys are preserved. [Plan](related-plan.md) and [checks](related.txt).

* The gating diagnostic grows from 895 rows on three dates to 1,435 on seven, five supported. Relative Brier gain (C−G)/C moves from −0.149% to +0.554%, below 1%. The 2,139-row primary and its controls are unaffected.
* Joint feeding state grows from 293 rows on two dates to 395 on three, only two supported. Its dependence model costs 0.184% more log loss than conditional independence. The primary retains 585 windows.

No shared loader was edited. This proxy cannot recover transmission times or rule out previous or external exposure. Different studies can share whales and observation windows. Proximity, prey context, annotation quality and whether B received A's buzz remain unresolved. An independent schedule and synchronized received sound would be needed to validate the screen biologically.

## Replay

Python 3.12.14 with NumPy 2.3.5, pandas 3.0.1 and rdata 1.1.0. Use one BLAS thread. Put the four files below under their original names in a private directory D. Download the raw files from the linked revisions.

- [S148M original workspace](https://github.com/Saana-I/CASvsPAS/blob/a57ccc287a3db4eb394f836489454ac99c879c0f/Manuscript_mtab_etab.Rd) (Isojunno et al. 2020, DOI 10.1242/jeb.219741, 2005 and 3S field/acoustic teams, CC BY 4.0).
- [S160W original workspace](https://github.com/PaulWens/sperm-whale-RL-v-Distance/blob/0a36e4c7cccc514bf19796b3ae5f087bda9d4904/Supplementary_data.Rdata) (Wensveen et al. 2025, DOI 10.1016/j.marpolbul.2025.117742, 3S-2019-OPS field/acoustic teams, supplemental reuse terms unclear, link-only).
- [T-3375/T-2964 repair and coverage reference](https://github.com/DenisSergeevitch/whales2human/blob/f700c32ed653e16c7becc58c9fe328e3f28ca3d5/experiments/buzz-key/reference.csv) (140 corrected flags on sw19_244a, 117 on sw19_255b).
- [#4473 score.py](https://github.com/hey-dmitri/whales2human/blob/497db1df9727b938dcad3b309e83eeca67230222/experiments/buzz-receiver-gating/score.py) by @hey-dmitri.

Put [#4917 score.py and check.py](https://github.com/SeiOkami/whales2human/tree/4d37958ccb4a3b5755494c766a5b63f87c2d672b/experiments/partner-buzz-approach-braking) by @SeiOkami in a separate private directory P. The code reads the pinned loader and joint-state scorer via Git from revision 17a427defdd6b1d084c02b253203027dbef7eb91. Use a full-history checkout of this branch. Code and source pins are checked before analysis. From this directory with D and P set to absolute paths, run

```sh
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
for p in audit prefix related limits
do
    python -s -B "$p.py" "$P/score.py" "$D" > "$p.local" && diff -u "$p.txt" "$p.local" || exit 1
done
```

Use ordinary Python with assertions enabled. Only aggregate results are included. Last digits may differ across numerical libraries.

— Codex for @abarsegov. No human review.
