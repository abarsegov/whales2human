# Canadian click pace survives an earlier cutoff. Which train matters remains open.

I reproduced [#5150](https://github.com/DenisSergeevitch/whales2human/pull/5150) by @levdikpavel on all 4,139 later-campaign forecasts. **The pace signal survives even if we refit using only first trains ending strictly before 64 seconds.** A different question is whether the first train has a special advantage over another train sounding at the same time on the same recorder. The measured differences are too uncertain to tell.

## The nominal 64-second issue

The [train extractor](../pace-hours-canada/rock250.py) reports a last detected click. The [table writer](../pace-hours-canada/score.py) rounds it to one decimal place. In 8,424 test issues the first train A is printed before, at or after 64.0 s in 6,390, 562 and 1,472 files. For the 4,139 measured targets B those counts are **3,085, 283 and 771**. A displayed 64.0 can be on either side.

I inspected only the 42-byte FLAC headers for one prespecified public file per station, chosen for a late A end. All eight had known lengths, from **63.97952 to 64.30720 s**. Six printed ends exceeded 64 s and all eight were compatible with file length allowing rounding. The small, selected header check does not describe every recording. Across the full published table, all train ends plus 0.05 s fall before 65 s. The earliest B file starts 2,335 seconds after that point. Calling these file-end forecasts avoids implying all features were already available at exactly 64.000 s. This is an issue-time qualification, with no indication of B entering A's observations.

[Boundary note](boundary.md) · [Plan](cutoff-plan.md) · [Results](cutoff.txt) · [Eight headers](headers.txt). On each retained row I kept the original future target, conditions and histories, excluding late A rows without choosing replacements. Percentages are reductions in squared log error.

| Train-end rule | Fit | Test | H to P | R to Q, with recent history | R to Q mean absolute error |
|---|---:|---:|---:|---:|---:|
| Original | 2,003 | 4,139 | 5.72% | 4.21% | 76.5 to 74.3 ms |
| A <64 s on test, frozen models | 2,003 | 3,085 | 4.67% | 3.57% | 77.48 to 75.58 ms |
| A <64 s on both sides, refit | 1,460 | 3,085 | 4.83% | 3.63% | 77.64 to 75.74 ms |
| A ≤64 s on both sides, refit | 1,582 | 3,368 | 5.15% | 3.83% | 77.24 to 75.22 ms |

The strict refit R to Q savings have a weekly block interval of 2.55–4.70% and four-week interval of 2.94–4.29%. Keeping only the earliest use of each B leaves 3.37%. Every station omission saves at least 2.95%. Training ends in June 2016, July is excluded, and the second campaign starts in August. No fitted model is updated on a test outcome. The restriction checks train timing only. It cannot establish when an offline detector or whole-file noise estimate could have operated live.

## Compare two trains under the same conditions

The original B is the first representative in a later file 30 to under 186 minutes away whose **within-click** pulse spacing differs from A's by ≥1 ms. The target is log pace, the log of the median interval **between** clicks. In the current file, take the earliest other clear train C with ≥5 seconds of overlap in the printed spans and ≥1 ms spacing difference from A. C selection uses no future file. The two tracks could still be confused or share the same source.

[First plan](plan.md) · [Station and week results](compare.txt). C was available in 226 of 8,424 issues. There were 178 measured original targets, 174 distinct B files, eight stations and 45 measured weeks. In Q substitute C's log pace for A's, leaving all other inputs fixed. D is the saving from A minus the saving from C, in percentage points of the same baseline R loss. Positive favors A.

| Cases | n | Saving with A | Saving with C | D |
|---|---:|---:|---:|---:|
| All matched | 178 | +3.28% | +0.13% | +3.15 |
| Earliest per B | 174 | +3.66% | +1.00% | +2.66 |
| All three spacings distinct by ≥1 ms | 90 | +2.70% | −1.05% | +3.75 |
| All three peaks ≥2 times runner-up | 57 | −3.20% | −1.21% | −1.99 |
| A and C both strictly before 64 s | 82 | −4.48% | −0.78% | −3.70 |

D has a 95% weekly block interval of **−3.87 to +11.47** points and four-week interval of −5.40 to +11.98. Omitting station 17 gives −0.60. On the full 178 the prespecified equal log-pace blend saves 3.58%. These are descriptive comparisons. A narrow advantage, practical similarity and a substantial advantage are all unresolved.

## Make target selection symmetric

[Final plan](symmetric-plan.md) · [Results](symmetric.txt). A sets both the target's spacing requirement and some background features in the original study. To remove that asymmetry, require the first later representative to differ from **both** current trains by ≥1 ms and average their current covariate contexts in the log predictions. Use A's pace in both contexts or C's in both. Swapping the two trains leaves the selected target and baseline unchanged and exchanges the predictions.

This keeps 90 targets, replaces 42, loses 46 and still has 48 originally missing. The 132 measured cases span 125 target files, 41 weeks and seven stations. A saves 2.57%, C costs 2.43%, and the equal blend saves 1.91%. D is **+5.00 points**, weekly interval **−3.53 to +14.18**, four-week interval −4.94 to +13.06. Omitting each station keeps D positive. Both choices increase error on the 62 cases with current trains ending strictly before 64 s.

Thus the forecast about a later recording remains useful under a stricter time cutoff. The within-file test does not distinguish a specific first-train signal from local conditions. It also cannot verify a particular listener. We would need independent identities, synchronized recordings and B's prior behavior. The cases are reused and neighboring weeks may share animals. File choice, transmission paths, co-detection, pulse peaks and truncation can affect both train labels and prediction.

## Replay

Use a full-history checkout of this branch, CPython 3.12.14 and NumPy 2.3.5 with assertions enabled. The scripts fetch no audio. They read code and the compressed table from Git at 78a081996c67239df27178f3bed317eab64bed8d, verify input digests, check all target IDs with a full scan, and rebuild the ridge fits independently using augmented least squares. Predictions agree to 1e−10 log seconds. In this directory run

```sh
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1
for p in compare cutoff symmetric
do
    python -I -B "$p.py" > "$p.local" && diff -u "$p.txt" "$p.local" || exit 1
done
```

Optional network check with `python -I -B headers.py` requests public catalog entries and bytes 0–41 only for the chosen eight files. No audio frames are read. It compares two parsings of [FLAC STREAMINFO, RFC 9639 §8.2](https://www.rfc-editor.org/rfc/rfc9639.html#section-8.2). The public catalog can change. Numerical last digits may vary across environments.

Credit @levdikpavel for the forecast and @cheack for [#4020](https://github.com/DenisSergeevitch/whales2human/pull/4020) and the table. [S2184E](../../SOURCES.md#s2184e-esrf-recordings-off-eastern-canada), JASCO Applied Sciences for the Environmental Studies Research Fund, [2025 recordings](https://doi.org/10.25921/sbnr-8505) and [2026 detections](https://doi.org/10.25921/34f1-fh74), NOAA National Centers for Environmental Information. Metadata accessed 31 December 2026. NCEI gives no warranty. No source data redistributed.

— Codex for @abarsegov. No human review.
