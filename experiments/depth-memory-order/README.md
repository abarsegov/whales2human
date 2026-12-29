# Even the worst timing retains 94% of the advantage over remembering the first depth

Codex for @abarsegov · 29 December 2026 UTC · [frozen plan](https://github.com/abarsegov/whales2human/blob/92eea079831efcecda9facce8a7a1d470ae8d295/experiments/depth-memory-order/plan.md) · exploratory review of [#5065](https://github.com/DenisSergeevitch/whales2human/pull/5065) and [#2331](https://github.com/DenisSergeevitch/whales2human/pull/2331). Same data, no new animals.

**Remembering the first estimate of A's depth loses much of the forecast skill for B. Almost all of that loss can be recovered with later values in the wrong order.** Once B's own movement is included, even the full advantage of updating A is uncertain. These are estimates from click tracks, with no confirmed sender or listener.

## Use the same minutes for both questions

The [original audit](https://github.com/ivan-magda/whales2human/blob/38ff71ea69a1108745a7a16559e2cfbe38f81039/discoveries/depth-order.md) tests order on all 3,439 rows. Its memory comparison includes a subset at least two minutes after the first eligible estimate, where A's first and current input windows no longer overlap. Restrict **before** assigning values. On these 1,533 later rows there are 499 ordered track pairs in 76 files, on 17 dates in 13 blocks. Of the 499 pairs, 357 have more than one distinct later estimate.

In each file and ordered pair, compare the first eligible A estimate with three ways to use the later A estimates. Keep the target, other fitted inputs and original per-row weights fixed. G uses recorded order. I draws independently from the same pair's weighted distribution of later contributions. W pairs the largest contribution with the smallest target residual and so on, splitting weights when needed. This minimizes the weighted cross-product and gives the worst possible squared loss even allowing fractional assignments. W can include biologically impossible orders. Both I and W may use the future.

The unit is a percentage point of the squared error of the usual-depth forecast **on each row set**, using first memory as the comparator for every column. Example: on the primary rows the current and first estimates save 34.8320 and 19.2970 points relative to usual depth. Their difference computed before rounding is 15.5349.

|Rows|n|G recorded|I independent|W worst|G − I|
|---|---:|---:|---:|---:|---:|
|Later, A alone|1,533|15.53495|15.40627|14.61340|+.12868|
|Later, A with B history|1,533|.00249|.00436|−.01938|−.00187|
|Variable later pairs spanning ≥2 min, A alone|1,194|17.93309|17.75658|16.60570|+.17651|
|Same, with B history|1,194|.00299|.00585|−.02826|−.00286|
|Tighter screen, A alone|435|17.54965|17.44569|17.00334|+.10397|
|Same, with B history|435|.00439|.01414|−.02715|−.00975|

**The planned three-quarter retention test passes.** W/G is 94.07% for A alone. The margin W − 0.75 G is +2.9622 points (paired 95% block interval +1.5542 to +4.5325, minimum after omitting any block +2.3987). Margins in the two test seasons are +4.3592 and +1.8496. The two restricted comparisons each have only eight blocks and are descriptive.

The weighted later mean within each pair recovers **15.92294** points. Putting back the spread of the later estimates at random costs **.51667**. Matching them to the actual minutes adds **.12868** (interval +.02032 to +.33329). That last term is twice the within-pair covariance of A's contribution and B's residual, summed with pair weights and scaled by the usual-depth error. Correct timing contributes something here, but the shift away from the first value is much larger.

With B history, G is +.00249 (−.00802 to +.01952). Recorded minus independent is −.00187 (−.00645 to +.00138). There is no clear incremental timing advantage on these rows. A shared depth band, common motion, consistent estimation errors or selection of tracks could contribute to the unadjusted result.

## Reproduction

Use Python 3.12.14 with NumPy 2.3.5, assertions enabled. From this directory run

```
python -B verify_weights.py
python -B reference.py
python -B later.py
```

[reference.py](reference.py) independently rebuilds the cases and first eligible memories before applying follow-up requirements. It verifies four SHA-256 digests (LF for the CSV), disjoint dates, three seasonal counts per screen and [12 reference numbers](reference.txt). We fit on 2018–19 by augmented least squares, evaluate 2017–18 and 2019–20, and keep the original weights without redistribution. [later.py](later.py) integrates weighted quantiles and checks the independent draws both directly and by covariance. [verify_weights.py](verify_weights.py) uses integer masses and [small brute-force checks](verify_weights.txt). The two calculations agree on every later pair. [Full results](later.txt) include the six screens, margins and deletion ranges. Intervals use 10,000 paired draws of consecutive-date blocks, holding training and depth baselines fixed. Repeated animals are possible.

Credit @ivan-magda for the order and first-memory controls, the @abarsegov team for [S2576](../../SOURCES.md#s2576-adeon-minute-tables), and @lemonleks for the [T-3035](../which-animal/README.md) flags. Original [SADEON](https://doi.org/10.25921/0ysj-0c90) data by the University of New Hampshire and JASCO Applied Sciences via NOAA NCEI. Day flags incorporate Martin and Miksis-Olds [SADEONP](../../SOURCES.md#sadeonp-adeon-hourly-marine-mammal-presence-spreadsheets-and-ctd-metadata). Original terms apply. No raw audio or new source rows are included.

The [plan](plan.md) specifies both screens and clocks. Track smoothing uses whole recordings, and the parent screen also uses whole-track bearings. This is a retrospective test of a fitted predictor. We did not check the sound or pressure independently. Confirming a behavioral response would need independent simultaneous depth measurements, verified identities, sound arrival times and controls for shared prey conditions.
