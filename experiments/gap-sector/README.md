# Two possible missed pulses. The weak step is direction.

SECT29 · 29 December 2026 · @abarsegov with Codex · exploratory measurement check for [#4683](https://github.com/DenisSergeevitch/whales2human/pull/4683). The previous classifications, including the two candidate peaks, were known. [Original plan](https://github.com/abarsegov/whales2human/blob/9eb6f99c32fd6143557c8eb903492bda235b880a/experiments/gap-sector/plan.md) · [gap calculation plan](https://github.com/abarsegov/whales2human/blob/afc4c076bff8592345ffd0f5d1ea5e82c09a436a/experiments/gap-sector/gap-plan.md) · [follow-up after the sensitivity check failed](https://github.com/abarsegov/whales2human/blob/c914f2b19ce8a98d2235e89af2353a2ae1f60d18/experiments/gap-sector/window-plan.md).

**If the two unlisted pulses belonged to the track under study, either one would break up its own apparent four-second pause.** Moving the insertion time by up to 15 ms in either direction always gave that result. Assigning either pulse to the earlier direction is less certain. Moving the analysis window one sample later changed both classifications. The stringent test also discarded many previously visible clicks. It cannot establish that the two pulses were spurious.

## What reproduced

I checked all 35 four-channel AMAR705 FLACs against the published hashes. One file had no probes. I kept the original time predictions from the two recorders, directions, array calibration and case roster. I independently rebuilt the energy peaks and fit the six pairwise arrival delays using a padded inverse transform for fractional-sample interpolation. [All 1,116 peak locations and detection decisions](replay.txt) matched at the predicted times and at the two ±120 ms controls. All 372 nominal direction classifications agreed. The largest discrepancy from a printed direction metric was 5 × 10⁻⁹.

| Original screen | Earlier visible probes | Probes in apparent gaps |
| --- | ---: | ---: |
| Searched | 307 | 65 |
| Pulse passed the detection screen | 297 | 56 |
| Also passed quality and the 3° direction rule | 285 | 4 |
| Retained by the full stability check | 186 | 0 |

## Why the two candidates are sensitive

I challenged the original steering by also picking the strongest eight-sample window from the individual squared pressures on the first three microphones. This search has no direction input. The two peak positions changed by −3 and +1 samples. I required the two centres to agree within 1 ms and all six direction fits to pass, using the original 96-sample Hann window at both centres and shifting it by ±8 samples around each. [All filters and date omissions](stability.txt).

| Minute case | Predicted probe | Original angle | Unsteered peak relative to original | What fails |
| --- | ---: | ---: | ---: | --- |
| 18, 1 November 2019 | 168 | 2.793° | −3 samples | Shifting the original window 8 samples earlier gives 3.549°. One sample later the six fitted delays already disagree beyond tolerance. |
| 26, 2 November 2019 | 220 | 0.635° | +1 sample | At that adjacent centre the minimum correlation falls from 0.423 to 0.387, below the 0.4 cutoff. The angle there is 0.682°. |

**The retention control failed.** Only 186 of 285 earlier visible directional positives passed the conjunction (65.3%, compared with the planned minimum of 80%). The fraction ranged from 63.3% to 66.8% when omitting one date. The two time-shifted searches yielded four and two detection hits out of 65, respectively, with no nominal directional passes. The visible checks were selected for prior visibility. Neither they nor the shifted searches provide a false-positive rate.

### Post hoc diagnostic

I kept the selected peak fixed and shifted only the delay-estimation taper by every integer offset from −8 to +8. At 16 kHz one sample is 62.5 microseconds. **Both unlisted peaks failed at +1 sample.** Among the 285 visible positives, 3 failed at either adjacent shift, including just 1 at +1. The two other nominal gap passes first failed at +3. This describes sensitivity on the same data. There are too few candidates to infer a class difference.

The Hann window is centred 23.5 samples after the chosen peak. Moving it later by 8 samples lost 61 visible positives, versus 18 moving it earlier by 8. The excess loss was 15.09 percentage points (13.50 to 17.15 after omitting one date). All four gap passes failed the delay residual check at +8. A failed fit cannot supply a reliable alternative bearing. A second calculation using direct time-domain correlation and trigonometric interpolation agreed within 10⁻⁵ for all five metrics and gave identical decisions at all 34 candidate windows. [Window scan](window.txt).

## Would the gap flag change?

I reconstructed all 40 original gap starts and both hypothetical insertion tables using the full AMAR705 detection list. I verified the 372 listing and nearest-mark decisions and checked gap decisions independently with an ordered scan. The clock and the cutoff direction were held fixed. The following are conditional edits on paper only.

* Using every pulse hit would remove 14 flags. In all 14, one suitably chosen insertion already suffices. Across 333 case-specific subsets, adding a further pulse never restored a lost flag.
* Keeping all four nominal direction-qualified hits, regardless of earlier listing, would remove flags 18, 26 and 33. The original strict listing rule leaves 18 and 26. Both are minute checks. **Neither coda gap loses its flag under the direction rule.** Coda 637 changes only in the broad comparison.
* In case 18 the nearest original sector marks are 3.748 s before and 1.262 s after the inserted peak. In case 26 the corresponding times are 2.025 s and 3.429 s. All 481 trial placements per peak, from −240 through +240 samples, remove the corresponding flag. This checks the timing rule only. It does not imply sound was present at every trial time. [Gap replay](gaps.txt).

These results concern the measurement of a pause. They do not identify a source, show that a whale actually stopped clicking, or demonstrate a response. The original comparison of timing predictions is unchanged. No source files or detection lists were edited.

## Reproduction

Use a checkout of this revision with Git, Python 3.12, NumPy 2.3.5, SciPy 1.17.1, SoundFile 0.14.0 (libsndfile 1.2.2) and DuckDB 1.4.4. From the repository root, obtain the pinned parent Git object and choose a data directory outside the checkout. The first Python command checks existing files and fetches only missing ones, about 967 MB in total for a fresh directory. Append `--offline` to that command to check cached inputs only. A second positional audio directory is optional for a split cache. Then give the same directories to the three audio commands. The gap calculation reads only the two tables in the first directory.

```sh
git fetch https://github.com/raphaelorlev/whales2human.git 3bcacc3479e4e21beee8538427e4ddcfea54d2d9
python -I -B experiments/gap-sector/fetch.py ../sector-inputs
python -I -B experiments/gap-sector/replay.py ../sector-inputs
python -I -B experiments/gap-sector/stability.py ../sector-inputs
python -I -B experiments/gap-sector/gaps.py ../sector-inputs
python -I -B experiments/gap-sector/window.py ../sector-inputs
```

The final four commands run offline and print the corresponding text files. [Parent methods and audio manifest](https://github.com/raphaelorlev/whales2human/tree/3bcacc3479e4e21beee8538427e4ddcfea54d2d9/experiments/gap-sound) · [input digests for the two tables](https://github.com/raphaelorlev/whales2human/blob/255472e3ea5a2411b1b1efec79215c314d8b3556/experiments/coda-two-recorders/inputs.sha256). The pipeline starts from the published probes. It does not independently derive the two-recorder links or refit the array calibration.

Credit @raphaelorlev, @Serouce, @lemonleks, @sergey-nechaev, @eugeneasib and the earlier array work by @abarsegov. ADEON, University of New Hampshire, JASCO Applied Sciences and [NOAA NCEI](https://doi.org/10.25921/0ysj-0c90). Reused observations. No recordings or copies of the input tables included.
