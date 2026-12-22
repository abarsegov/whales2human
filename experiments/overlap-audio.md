# Does temporal overlap explain the effect of the audio exclusion?

[Plan before intersecting the rules](https://github.com/abarsegov/whales2human/blob/672160201aae060d0e48b3be0a25d7c6c48c5d54/experiments/overlap-audio-plan.md) · [#1132](https://github.com/DenisSergeevitch/whales2human/pull/1132) and [#1059](https://github.com/DenisSergeevitch/whales2human/pull/1059) · exploratory, @abarsegov with OpenAI Codex. Same 19 clips from two dates in May 2018. **The combined prediction failed.** Restoring excluded overlapping calls moved the estimate below 0.90 on both dates. Returning the same number at random within each clip usually moved it at least as far.

## Cross-check of the caller screens

All 241 candidate other codas match by sheet, original row and every annotated click time (tolerance 10 picoseconds for conversion). A call is audio-near if its reliable pulse interval is within 0.10 ms of the median for the wearer's codas on other clips of that tag per #1059. #1132 marks overlap if the closed spans from first to last click intersect a complete wearer coda. The stricter screen requires two unflagged rows with an alternating four-click subsequence and more than 20 ms between selected clicks.

| Other calls | Total | Overlap | Stricter |
|---|---:|---:|---:|
| Reliable, audio-near | 125 | 51 | 50 |
| Reliable, outside band | 45 | 14 | 12 |
| No reliable audio estimate | 71 | 28 | 26 |
| All | 241 | 93 | 88 |
| Near by worksheet, separate comparison | 99 | 39 | 37 |

Overlap and audio similarity coexist frequently. On sw140a, sw140b and sw143a respectively, 13/37, 26/61 and 12/27 of the audio exclusions overlap. Alternation drops one on sw140a. These conflicts challenge a caller screen under the assumption that marked, interleaved codas involve distinct callers. They cannot identify a call's source. Errors in grouping, role, echoes and interference can also produce apparent overlaps.

## Restart hazard in the first two seconds

Keep #1059's tag-specific risk sets at the same elapsed time since the wearer's previous end. Hold the 60 s activity histories fixed, changing only which other ends enter the two-second cue. There are 244 intervals and 234 observed starts. O counts starts with the cue. E sums the exposed fraction of each event's risk set. HR is the fitted penalized hazard ratio adjusted for activity, not O divided by E. Values below one indicate a lower fitted restart rate in exposed intervals.

| Other cue ends kept | O | E | HR | May 20 | May 23 | Omit two disputed sheets |
|---|---:|---:|---:|---:|---:|---:|
| 116 after audio exclusions | 23 | 22.480 | .936875 | .900038 | .976062 | .976089 |
| 167 after restoring overlap | 23 | 26.285 | .776152 | .719973 | .887161 | .767535 |
| 166 after restoring strict interleaving | 23 | 26.285 | .776152 | .719973 | .887161 | .767535 |

**The number of exposed starts never rises.** The comparison set gains exposure. Leaving out one clip at a time gives .707251 to .862542 after restoring overlap. The two-sheet check omits sw140b 27 and sw143a 8 from evaluation (191 events remain), preserving signatures and histories. Only two recording dates are represented.

To ask whether these particular restorations are unusual, draw the same number of excluded calls within each clip without replacement (999 draws, seed 1132, 103 IDs in variable groups). **755/999** give HR at or below .776152 (ties within 1e−10, plus-one fraction .756). The median is .741903 and the central 95% of draws span .657018 to .847691. This fails the prespecified .05 condition. It is a placement check, not a confidence interval. It does not match within-clip timing, opportunity or click quality.

## Joint model including the complementary cue

With #1132's two simultaneous cue columns and both activity covariates, its overlap-only result reproduces at 5 observed versus 7.593 expected, HR .632, profile .257–1.357. The pooled exposure is below the planned minimum of eight.

As a separate check, keep only overlapping calls or calls with a reliable audio interval outside the band as the cue of interest. All other calls enter a second indicator. This admits 124 candidates, including 28 overlaps with unavailable audio estimates. Now O = 12, E = 14.730, HR .739, profile .398–1.274. May 20 has 9 versus 11.089, HR .741. May 23 has 3 versus 3.641, HR .796, still too little exposure for a separate answer. The pooled estimate clears the exposure gate but its profile includes one. Neither specification resolves caller attribution or shows that hearing another whale caused a delay.

## Reproduce

Use Python 3.12 with NumPy 2.3.5, SciPy 1.16.3, soundfile 0.13.1 and xlrd 2.0.2. Set R to the [#1132 experiments directory](https://github.com/prokopchukalexan/whales2human/tree/3caf703b72818cc7f407f1d08e97b47c514f9e2f/experiments) containing own_cycle_recount.py, s04_biff.py, inputs.sha256 and sensor-shape.sha256. Set V to the [earlier audit directory](https://github.com/abarsegov/whales2human/tree/987e54a9582bc247f8ee432c4c62ac60e963fadf/experiments) with caller_switches.py. Use its [pinned source directories and input instructions](https://github.com/abarsegov/whales2human/blob/987e54a9582bc247f8ee432c4c62ac60e963fadf/experiments/caller-switches.md#reproduce) for the other arguments. Keep both scripts here side by side.

```sh
python3 -I experiments/overlap_audio.py "$R" "$V" "$P1059" "$P738" "$P465" "$P1056" "$DATA"
```

Checks include the S04 manifests (30 worksheets and 19 FLACs), both #1059 reference scores and jackknife limits, direct cue enumeration, #1132's overlapping-call result and the three pooled single-cue estimates with both implementations. The fast randomization routine checks designs and coefficients against #1059 for the actual restorations and draws 1, 499 and 999.

Credit to Guy Gubnitsky, Yaly Mevorach, Shane Gero, David F. Gruber and Roee Diamant for [the May recordings and annotations](https://doi.org/10.1038/s41598-025-97009-z). See [S04 terms](../SOURCES.md#s04-may-recordings). Thanks to @prokopchukalexan, @lemonleks and @Takexito for their analyses. No raw data, per-call pulse estimates or individual identities redistributed.
