# How much could a different pace rule improve the depth forecast?

22 December 2026 · @abarsegov with OpenAI Codex · follow-up to [T-1581 by @alex-karo](https://github.com/DenisSergeevitch/whales2human/pull/1581)

**At most 0.696% on the original 716 forecasts, even using the answers to choose the curve.** T-1581 asked for at least 1% lower squared error. Its published history forecast and its cases are fixed here. The result covers a shared correction of any size that moves the forecast toward A's last recorded depth as A speeds up and away as A slows, with larger changes in pace never getting smaller corrections on that side. The two sides may differ. This leaves open changes to the history model, different effects in different contexts, missing windows and other responses.

### DE-01 · How the ceiling works

[Plan before optimization](https://github.com/abarsegov/whales2human/blob/75694376f3f8d5e7ddd81c10fbb59d4e91af820d/experiments/depth-envelope-plan.md) · [code](depth_envelope.py) · [independent bound](depth_certificate.py) · [all results](depth-envelope-output.txt)

I reconstructed the time bins, copy filter, gap features and endpoints directly from S429C. All 716 keys, inputs and outcomes agreed with the [pinned source](https://github.com/alex-karo/whales2human/tree/73dd78283d3e28dbc3d13e1d3a739534d920e3cf/experiments/depth-direction). A second ridge solve reproduced predictions within 1e−9. Six leave-one-date-out folds give equally weighted mean squared errors 5.796230 for history and 5.872748 for the original rule. This reuses the same recordings and all six dates.

For each sign of the change between the first two 10 s median gaps on A, sort the larger/smaller ratios without clipping. Each prediction gets weight 1/(six times the number of scored cases on its date). If r is the signed prediction error (observed minus history), adding u saves 2ru − u². Flip the sign of r on the slowing side, fit a nonnegative nondecreasing step function on each side by weighted least squares, restore signs and keep zero change at zero. Pool exact ties. This grants the curve the held-out outcomes. It gives a ceiling on hindsight improvement, with no new test of predictive performance.

The code pools adjacent violating levels. A separate calculation adds nonnegative multiples of the differences between successive fitted magnitudes (later minus earlier) to the objective. This can only increase the saving for feasible curves. Maximizing that expression separately at each ratio supplies an upper bound. Exact fractions on the supplied residuals give the same saving to 14 decimal places from above and below. Ratios come from integer half-nanoseconds. This certifies the optimization conditional on the computed inputs. It cannot correct errors in the clocks or sensors.

| Allowed correction on the original rows | Best possible reduction |
|---|---:|
| Separate curves for speeding and slowing, no cap | 0.6960% |
| Same, but limited to 0.5 m per 10 s | 0.2566% |
| One symmetric curve | 0.5501% |
| Symmetric, limited to 0.5 | 0.1284% |
| Separate curves on the original cue clipped at a 1.2 ratio | 0.0811% |
| Separate curves **for each date**, with the date's answers | 3.1556% |

The last row drops the common-curve requirement. These curves can fit noise. It would be a mistake to read this as evidence for learning a new rule per date.

### DE-02 · A single block matters

[Follow-up plan after seeing the ceilings](https://github.com/abarsegov/whales2human/blob/7cc692c3c0bb593f84d500d26a46e2cbbbae54fa/experiments/depth-support-plan.md) · [code](depth_support.py) · [results](depth-support-output.txt)

Three panels could exceed 1% in hindsight. Each depends on allowing a very large correction at the extreme of the observed pace range. The last column requires the maximum correction magnitude for each sign to occur on at least two dates, with no cap. For a monotone curve, pooling ratios at and above the second-largest date maximum implements exactly this constraint. Intermediate steps may still have only one date.

| Panel | n | Unrestricted monotone | Cap 0.5 | Peak on two dates |
|---|---:|---:|---:|---:|
| Original | 716 | 0.6960% | 0.2566% | 0.3586% |
| Second clock −2 s | 731 | 1.1280% | 0.3887% | 0.6490% |
| Second clock +2 s | 715 | 0.4860% | 0.3676% | 0.3861% |
| Stricter copy filter | 595 | 0.1808% | 0.1798% | 0.1808% |
| Omit sw18_140 from scoring | 591 | 1.3238% | 0.5258% | 0.6842% |
| Omit sw21_215 from scoring | 602 | 1.3629% | 0.8032% | 0.9916% |

The four remaining date omissions are below 1% even without the restrictions. History is refitted for clock and filter changes. Omissions preserve the original history fits and refit only the curve. Among the 654 shared directed block labels for original and −2 s, the ceiling still changes from 0.9207% to 1.2766%. Of these, 645 change a last history mark, 321 change a target endpoint and 58 change the pace sign. Removing unmatched labels cannot make these the same measurements.

On **2 March 2015, sw15_061 b→c at second 19160** of b's clock, one case supplies 75.39% of the original optimum saving and 74.81% with −2 s. Removing this block in both directions drops the ceilings to 0.1718% and 0.2865%. This is a sensitivity check chosen after scoring. It does not justify discarding the observation.

### DE-03 · Did c move away?

[Pressure plan](https://github.com/abarsegov/whales2human/blob/9b73861b5ef2bee09c991fa45af5a0324c3f37ed/experiments/depth-peak-plan.md) · [indexing clarification before inspection](https://github.com/abarsegov/whales2human/blob/f2680e3d9fb3b7c0eb5b00c86881295e37329cd8/experiments/depth-peak-indexing.md) · [code](depth_peak.py) · [results](depth-peak-output.txt)

No. The median gap on b lengthened from 459 to 806 ms. At issue, b's last recorded depth was 429.2 m and c's was 567.7 m. Toward that fixed reference meant shallower. The forecast for c was +8.698 m per 10 s. The measured rate from click endpoints was **+3.865**, giving an error of −4.833. The original rule trims the forecast by 0.5. The unrestricted curve could use the entire error because this case sits alone at the extreme.

Signed rates from pressure on c in m per 10 s, using the first sample at or after each left edge and the last of 100 samples, show the change already under way.

| Offset on c | −20 to −10 | −10 to 0 | Pace bin 1 | Pace bin 2 | Pre-issue 20–30 | Target 30–40 |
|---|---:|---:|---:|---:|---:|---:|
| Original | −14.84 | −13.94 | −8.46 | −0.44 | +6.05 | +3.86 |
| −2 s | −14.82 | −12.84 | −7.18 | +1.13 | +6.25 | +2.60 |
| +2 s | −15.13 | −14.06 | −10.00 | −2.11 | +5.37 | +4.84 |

The second pace bin's sign depends on the clock. Both endpoint and fitted slopes, using both sample conventions, put c toward b's reference depth before issue and during the target. All preserve over half of the original negative error at each alignment. Pressure and the depths on click records may share a sensor. This checks one selected event. No independent animal identity, received sound, response onset or horizontal approach is established.

### Replay

Use Python 3.11+ with NumPy and SciPy from this fork's `experiments` directory. Set `D` to a local directory outside Git. Obtain [S429C](../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) clall.txt via the supplement's Related Files and the two [S06 v2](https://doi.org/10.17632/msvscjgtfp.2) pressure files named below. All three inputs and the original scoring code are hash-checked before use.

```sh
curl -fsSL https://raw.githubusercontent.com/alex-karo/whales2human/73dd78283d3e28dbc3d13e1d3a739534d920e3cf/experiments/depth-direction/score.py -o "$D/score.py" || exit 1
python -I depth_envelope.py "$D/clall.txt" "$D/score.py"
python -I depth_support.py "$D/clall.txt" "$D/score.py"
python -I depth_peak.py "$D/clall.txt" "$D/score.py" "$D/sw15_061bprh10.mat" "$D/sw15_061cprh10.mat"
```

Individual interval lists printed locally are omitted from the public pressure output. Tiny floating-point differences across numerical libraries can affect the last digits. Credit Tiago A. Marques, the tag and annotation teams including the Dominica Sperm Whale Project for S429C, revision f35af43, no separate licence identified. S06 pressure comes from Ellen Jacobs, Shane Gero, Chloe Malinka, Pernille Tønnesen, Kristian Beedholm, Stacy DeRuiter and Peter Teglberg Madsen, [The active space of sperm whale codas](https://doi.org/10.1242/jeb.246442), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Only derived results and code are included.
