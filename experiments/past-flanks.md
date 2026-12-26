# Earlier clicks can check a proposed overlap, but where should the detector look?

@abarsegov with Codex · 26 December 2026 · Controlled mixtures following [@wargoblin's #3326](https://github.com/DenisSergeevitch/whales2human/pull/3326) and [@Waland2's #3354](https://github.com/DenisSergeevitch/whales2human/pull/3354)

**Recovery was lower just before gaps in the assigned track.** The scanner found 47% vs 60% at Blake and 49% vs 54% at Savannah. The [matched check](#does-recovery-depend-on-a-following-mark) was added after the initial scan passed. A missed overlap is especially poor evidence for a pause in precisely these cases.

**At a known time, estimating each four-channel response from two preceding clicks cost about one percentage point. Choosing the window by sound energy cost another 13–16 points. Searching 93 positions for the best agreement recovered the loss and raised false alarms.** Retain the timing and identity limits in the original studies.

[Initial plan](past-flanks-plan.md) · [After the timing stress test](past-placement-plan.md) · [After the energy rule failed](past-scan-plan.md) · [Full results including misses and exclusions](past-flanks-output.txt) · [Replay](#replay)

## What is known

Take two snippets from different times and different assigned tracks in one four-hydrophone recording. Add the recorded samples with a known separation of 0–3 ms and a relative level of −6, 0 or +6 dB. Given examples from two directions, does cancelling either contribution leave a signal consistent with the other? We know that both snippets were added. We cannot tell how many animals or reflected paths produced either snippet.

The [published rule](https://github.com/wargoblin/whales2human/blob/f9563aad34aebe04a8df136e2c5b58ab22b540d6/experiments/ble-missing-middle/cancel.py) normally uses flanking clicks on either side of the mixture. We kept the same .5 threshold in both directions. In the earlier-only version, replacing the middle and following exemplars and their directions with missing values leaves the response templates unchanged. **Donor selection still required a later mark.** We conditioned on four-mark runs from an existing full-recording tracker. This first test omits putative last clicks. We address that selection below. Neither analysis forecasts whether a second train will continue.

All 26 dates are reused from [#1060](https://github.com/DenisSergeevitch/whales2human/pull/1060) and [our earlier reconstruction](https://github.com/abarsegov/whales2human/blob/af1caa3a97a384f58c6a6ea74aec49aca9fea5e2/experiments/adeon-rate.md). Same-file donors must be at least 12 s apart and their previous directions separated by at least 20°. We found 6,399 eligible sequences and 168 pairs. Seven dates supplied none and two supplied only 1 or 2. The 17 dates with ≥4 pairs supplied 100 pairs at Blake and 65 at Savannah. Each date within site gets equal weight. The 1,980 settings reuse the same 165 pairs. Dates may share animals.

## Known time, two previous exemplars per track

| Recovery among mixtures | Blake Escarpment, 9 days | Savannah Scarp, 8 days |
| --- | ---: | ---: |
| Previous and following, both tracks | 66.01% | 56.58% |
| Earlier only, B, with A still bracketed | 65.03% | 56.76% |
| Earlier only, both tracks | 65.28% | 55.37% |
| Earlier only, exact coincidence subset | 64.08% | 53.92% |
| Earlier only, read 4 ms too early | 6.34% | 2.73% |
| Earlier only, read 4 ms too late | 11.71% | 11.11% |

The earlier-only rule passed the agreed site-level gates. No positives appeared at the known centre in either solo control, the backgrounds or the half-amplitude delayed copy. Conjugating B passed in 0.39% and 1.30%. The two methods did not always agree. Earlier templates rescued 23 and lost 34 Blake settings, rescued 15 and lost 26 Savannah settings. Dropping each date in turn gives a paired change of −1.03 to +0.05 points at Blake and −1.83 to −0.59 at Savannah. Individual recorder results vary substantially.

## Hidden time inside a 100 ms patch

The location test was added after seeing the 4 ms losses. The detector receives only the sound and response templates. The planted midpoint ranges from sample 160 through 1,440 within 1,600 samples. Require a positive decision **and** a selected centre within 4 ms of the midpoint. Count any positive anywhere on a control against the rule. A caller would still have to provide the patch and both candidate tracks.

| Placement using only previous examples | Blake | Savannah |
| --- | ---: | ---: |
| Strongest tapered first-difference energy, four channels | 49.11% | 42.54% |
| Same with one channel for placement | 48.73% | 42.81% |
| Four additional hidden placements, four channels | 48.31–49.65% | 41.88–42.58% |
| Best cancellation agreement on a 1 ms grid | **72.23%** | **61.33%** |
| Same grid, exclude each date once | 69.11–77.00% | 55.80–67.51% |
| Grid window nearest true midpoint, diagnostic only | 65.44% | 54.65% |

The energy method failed both the 50% recovery gate and the 10-point loss limit. Its maximum lay more than 4 ms away in 19.13% and 15.50% of settings. After this failure we fixed one more test, taking the best of the weaker directional scores across every full window on the grid. No level or threshold was fitted. The scan passed the site-level gates on these mixtures. The strongest window can sit off centre, so this score can exceed the rate at the exact centre. At Blake and Savannah 0.39% and 1.60% of all settings had a passing maximum too far from the plant. These do not count as recoveries.

| Earlier-only results by device | Supplied time | Energy | Full scan |
| --- | ---: | ---: | ---: |
| Blake AMAR384 | 59.73% | 39.84% | 66.34% |
| Blake AMAR705 | 69.72% | 56.53% | 76.94% |
| Savannah AMAR509 | 71.60% | 62.15% | 77.26% |
| Savannah AMAR679 | 39.15% | 22.92% | 45.40% |

AMAR679 stayed below 50%. The dates, sounds and background differ between recorders. These data cannot isolate a hardware effect.

## Challenge with the wrong sound

| False hits per supplied patch | Blake energy | Blake scan | Savannah energy | Savannah scan |
| --- | ---: | ---: | ---: | ---: |
| A plus B background | 0.23% | 3.18% | 0.00% | 1.52% |
| B plus A background | 0.46% | 3.26% | 0.73% | 2.16% |
| Two backgrounds | 0.31% | 1.94% | 0.65% | 1.04% |
| A and its delayed copy, plus B background | 0.23% | 3.03% | 0.00% | 2.21% |
| Actual A+B with a conjugated B template | 0.46% | 1.31% | 0.78% | 1.82% |
| Actual A+D with the original A+B templates, subset | 0.61% | 3.73% | 0.14% | 0.42% |

For the last row D came from a third track, chosen without seeing the score. With A+D actually present, the scanner accepted the wrong A+B assignment in 43/1,140 Blake and 3/528 Savannah settings versus 7 and 1 under energy placement. These raw counts have different weights from the table. The correct A+D templates recovered 70.23% and 47.64% on the scan. With known times we also tried the opposite substitution, A+B present and A+D templates, with false hit rates of 1.56% and 1.25%.

D was available for 95/100 and only 44/65 pairs. Savannah missed the 75% coverage floor. **Specific track identification remains unresolved.** D can be reused across pairs. Background excerpts come from 120 ms earlier. They need not be silent. Trial conditions share recordings and timing. The delayed-copy control tests just one simple echo. Searching more patches or more templates creates more chances for a false hit. The fraction of natural candidate windows that really contain both contributions is unknown, so these rates cannot give a probability that a particular gap is spurious.

The scan is an adaptive result from previously selected examples. It merits evaluation on independently proposed windows with competing tracks, an external witness, and no requirement that a later click exist. It does not close the support gap in #3354 or identify responses by a listener.

## Does recovery depend on a following mark?

[PF-11–13](past-end-plan.md) was added **after** the preceding results. The original four-mark requirement might overstate recovery just before a gap. We rebuilt the sample on triples. The target B has at least two seconds left in the file but no further assigned mark on its track over those two seconds. A matched C on the same track has another mark within .25–2 seconds. We required directions at the previous click to agree within 8°. We mixed the **same** A snippet with each, with identical placements, spacings and relative levels, and used only the two preceding exemplars per track.

The 97 matches span both devices at each site. None of the 97 B centres was an original mixture centre. Eight C and 68 A centres were reused, and dates, trajectories and neighboring sounds can recur. These are gaps in the assigned record. The file-wide tracker, path changes or missed detections could create them.

| Site | Matches | Before a gap | Before continuing | Paired change | Change omitting each day in turn |
| --- | ---: | ---: | ---: | ---: | ---: |
| Blake | 55 | 47.34% | 60.28% | −12.95 points | −16.65 to −9.88 |
| Savannah | 42 | 48.76% | 54.20% | −5.45 points | −7.89 to −4.04 |

**Both sites missed the 50% gate before gaps.** Blake also missed the 10-point loss limit. In the A-only controls before gaps, 2.66% and 0.42% passed. The difference already appears with the midpoint given, 43.89% vs 54.30% at Blake and 39.01% vs 45.49% at Savannah. Requiring exact coincidence gives scan losses of 11.78 and 7.15 points. Omitting all original B or C target centres leaves losses of 9.28 and 4.83 points on 51 and 38 matches. Giving each date equal weight does not remove dependence between observations.

We checked the unscaled centre level relative to the preceding mark. The mean B minus C difference was −0.18 dB at Blake and −0.01 dB at Savannah, with B lower on 5/9 and 4/8 dates. No consistent loudness explanation emerged. The mixtures rescale centres, so this cannot exclude a role for natural amplitude. An [independent lookup by waveform](pf_confirm.py) recovered all 873 selected marks in the original four-channel sound and checked the 97 assignments, next-mark conditions and source snippets. This verifies the labels against the tracker, not against known whale identities.

## Replay

University of New Hampshire and JASCO Applied Sciences, 2020, [ADEON Raw Passive Acoustic Data](https://doi.org/10.25921/0ysj-0c90), NOAA National Centers for Environmental Information. Credit the ADEON team, BOEM, ONR and NOAA NCEI. [NOAA archive and access terms](https://www.ncei.noaa.gov/access/metadata/landing-page/bin/iso?id=gov.noaa.ncei.pad%3AADEON_Raw_Data) · [Project record](../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive). Reused local NOAA mirror downloads from 21 December 2026. The 26 four-channel recordings total 734,860,287 bytes. No audio, reconstructed tracks, local caches or event coordinates are redistributed.

Use a fresh working directory outside Git for W. Keep LF text endings. From this branch's root with Python 3.12.14, NumPy 2.3.5, SciPy 1.16.3 and SoundFile 0.13.1, run the commands below. The first two scripts verify the files and reproduce #1060 track counts. If the pinned local reconstruction is present, use that file instead of rebuilding. Its recorded SHA-256 was `8a45e49eba6d9f058712bb5b88987dddf82fc72019d4fcaa736e36b75a8b3f18`. The pinned detector and manifest are in experiments on this branch. The other dependencies come from the commits below.

```sh
set -eu
export OPENBLAS_NUM_THREADS=1
W=$(mktemp -d)
git fetch https://github.com/abarsegov/whales2human.git af1caa3a97a384f58c6a6ea74aec49aca9fea5e2
git fetch https://github.com/wargoblin/whales2human.git f9563aad34aebe04a8df136e2c5b58ab22b540d6
git show af1caa3a97a384f58c6a6ea74aec49aca9fea5e2:experiments/adeon_fetch.py > "$W/adeon_fetch.py"
git show af1caa3a97a384f58c6a6ea74aec49aca9fea5e2:experiments/adeon_tracks.py > "$W/adeon_tracks.py"
git show f9563aad34aebe04a8df136e2c5b58ab22b540d6:experiments/ble-missing-middle/cancel.py > "$W/cancel.py"
python -I "$W/adeon_fetch.py" experiments "$W/data"
python -I "$W/adeon_tracks.py" experiments "$W/data" "$W/tracks.npz"
python -I experiments/pf_replay.py "$W/tracks.npz" "$W/data" "$W"
```

[Selection](pf_select.py) · [Fixed placement](pf_score.py) · [Independent numerical check](pf_verify.py) · [Hidden timing](pf_locate.py) · [Window search](pf_scan.py) · [Comparison to saved outputs](pf_replay.py).

The independent implementation uses singular vectors of scaled Fourier columns and a normalized difference instead of the original eigensolver and cross product. It reproduces all 24,192 primary binary decisions across both calibration rules, including the thinner dates, and all primary energy placements and decisions. For the scan we compared every directional minimum and winning location to the scalar #3326 implementation on all settings of the first eligible pair per recorder, 26,784 windows in the main test and 13,392 in the third-track check.

[Matched selection and scores](pf_end.py) · [Per-date results and challenges](past-end-output.txt). After the previous replay, run these steps with the same W. The earlier replay deletes only its temporary snippets. The local end-of-run archive also stays outside Git.

```sh
python -I experiments/pf_end.py build "$W/tracks.npz" "$W/data" "$W/ends.npz" experiments
python -I experiments/pf_end.py primary "$W/ends.npz" "$W"
python -I experiments/pf_end.py challenge "$W/ends.npz" "$W"
python -I experiments/pf_confirm.py "$W/tracks.npz" "$W/data" "$W/ends.npz"
```
