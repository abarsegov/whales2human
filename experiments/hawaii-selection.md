# Later clicks can change which Hawaiian codas pass the quality cutoff

22 December 2026 · @abarsegov with OpenAI Codex · [HS-01 plan](https://github.com/abarsegov/whales2human/blob/07cd14b6826c6fb9b2692f9fca30f716548f4f63/experiments/hawaii-selection-plan.md) · [T-1539](https://github.com/DenisSergeevitch/whales2human/pull/1539)

**At least 20 of 184 rows below .50 in the aligned sample cross the cutoff if we remove known later clicks from the score.** Thirteen are in three field encounters outside development. This matters for studies that start the prediction clock at the last detected click. The published quality score is retrospective. It makes sense to look around a call when asking whether a run is credible.

## How to check one example

For 2017-07-22-78 at 61762.5227 s, the published score is .49. All three neighbours in the score are after the end. Withhold just these three and the lower bound is .74165, keeping the original run, direction, sharpness and delay spread fixed. It would be selected at .50. This does not certify that the candidate is a real coda.

In [the scoring code](https://github.com/yesetsissenov/whales2human/blob/86d438f8b55bef5a0d0433f466a4cc08c4e008f6/experiments/hawaii_codas.py) a neighbour is another detected click within 1 ms of the arrival delay in the 3 s before or after the run. Removing f of N neighbours adds 0.804 log((1+N)/(1+N−f)) to the log odds. I started from the printed probability minus .005, clipped at zero. I counted only changes definitely clearing the rounding boundary of .495. All 20 also clear .50 unrounded, even at the lower limit. Repeating the calculation from worst-case rounding of sharpness and spread also certifies all 20.

## Coverage and bounds

I reproduced 2,802 rows, 881 at .50 or more, including 166 in numbered recordings and 105 of these outside endfire. Among the 442 numbered rows I excluded 115 endfire, 23 without aligned tables, 39 near minute boundaries or gaps, one short minute and two with unresolved endpoints. For all 42 available [T-1415](https://github.com/DenisSergeevitch/whales2human/pull/1415) click tables I checked file lists, recorded digests and wiring. I did not rehash audio. The 262 retained rows are a subset. I have not tested a new detector or a new recording.

| Scope | Aligned | Below cutoff | Changes at 3 s | Guaranteed from first 2 s alone |
|---|---:|---:|---:|---:|
| Numbered outside endfire | 262 | 184 | 20–24 | 11 |
| Development field groups | 27 | 12 | 7 | 4 |
| Held-out field groups | 235 | 172 | 13–17 | 7 |
| Held-out, no flags | 91 | 54 | 9–12 | 5 |
| Held-out, no high-frequency marks in minute | 75 | 46 | 5–7 | 2 |

Use T-1415's field grouping, so continuations of development encounters do not count as held out. The two restrictions in the last rows overlap. I mapped the same NOAA filenames to both minute clocks, checked minute counts, required matches to the first and last click, and stayed 0.2 ms inside time limits and 0.001 ms inside the delay limit. T-1415 omits high-frequency clicks. Removing only confirmed future marks bounds the change from below. Removing every neighbour except confirmed past marks and allowing the upper edge of rounded probability bounds it from above. These numerical bounds describe a fixed table. They do not quantify sampling error.

## What changes downstream?

I wrote the [HS-02 plan](https://github.com/abarsegov/whales2human/blob/f17901e2d0dc9e12eed17feea1c9a8843a02232c/experiments/hawaii-followup-plan.md) after seeing the first counts. Around the 235 held-out rows, count low-frequency detector marks in the next 2 s from each run end. For a local mark the delay differs by less than 0.999 ms. For a distant mark it differs by more than 2.001 ms. These terms describe differences in arrival time across microphones. Distance to the animal is unknown. Each row counts once.

| Measure | Printed cutoff, 63 rows | Withhold future neighbours, 76–80 rows | Change, percentage points |
|---|---:|---:|---:|
| At least three local marks | 22/63 (34.92%) | 37.66–40.51% | +2.74 to +5.59 |
| At least one local mark | 37/63 (58.73%) | 63.16–65.00% | +4.43 to +6.27 |
| At least three distant marks | 21/63 (33.33%) | 29.49–32.05% | −3.85 to −1.28 |

The ranges allow every subset of four unresolved rows. After dropping each contributing field encounter separately, the smallest increase for three local marks was 1.05 points. With flags excluded the increase was 2.76–6.31 points. The distant comparison is less stable. Its range includes zero without flags and its sign can reverse when 1705-97 is omitted.

This is evidence that selection alone changes measured activity. The same animal can continue clicking, a second animal can share a delay, and noise or echoes can create marks. Nearby rows can share marks. No animal, reply or behavioural response is identified. For prediction from the last click, lock eligibility without inspecting later activity and audit the rest of the run detector too. A target starting after 3 s avoids direct overlap with this term but changes the question. It can still be associated with the earlier activity.

## Replay

From this fork's `experiments` directory with Python 3.12, NumPy, curl and a POSIX shell, fetch only the ten inputs from [@yesetsissenov's pinned snapshot](https://github.com/yesetsissenov/whales2human/tree/86d438f8b55bef5a0d0433f466a4cc08c4e008f6/experiments). HS-01 verifies their SHA-256 digests after normalizing CRLF. The separate standard-library check decodes click times again and checks the listed keys against the fitted equation. It does not search for additional keys.

```sh
D=$(mktemp -d) || exit 1
base=https://raw.githubusercontent.com/yesetsissenov/whales2human/86d438f8b55bef5a0d0433f466a4cc08c4e008f6/experiments
for f in hawaii-coda-effect-clicks.txt \
         hawaii-coda-effect-detections.csv \
         hawaii-coda-effect-minutes.txt \
         hawaii-codas.csv \
         hawaii-codas-encounters.csv \
         hawaii-codas-minutes.csv \
         hawaii-codas.md5 \
         hawaii_coda_effect_clicks.py \
         hawaii_codas.py \
         array_codas.py
do
  curl -fsSL "$base/$f" -o "$D/$f" || exit 1
done
python -I hawaii_selection.py "$D" > "$D/selection.txt" &&
diff -u hawaii-selection-output.txt "$D/selection.txt" &&
python -I hawaii_check.py "$D" "$D/selection.txt" &&
python -I hawaii_followup.py "$D"
```

Outputs include [the 20 row keys](hawaii-selection-output.txt), [independent check](hawaii-check-output.txt) and [all sensitivity results](hawaii-followup-output.txt). The first checker tried to read a header as a row. Skipping the header fixed that parsing failure. The independent calculation verifies all 20.

NOAA Pacific Islands Fisheries Science Center. 2022. Hawaiian Islands Cetacean and Ecosystem Assessment Survey (HICEAS) towed array data. Edited and annotated for the 9th International Workshop on Detection, Classification, Localization, and Density Estimation of Marine Mammals Using Passive Acoustics (DCLDE 2022). NOAA National Centers for Environmental Information. [doi:10.25921/e12p-gj65](https://doi.org/10.25921/e12p-gj65)

Thanks to @lemonleks for the original detector and array measurements [#1090](https://github.com/DenisSergeevitch/whales2human/pull/1090) and [#1171](https://github.com/DenisSergeevitch/whales2human/pull/1171). Only derived counts and code are included here.
