# No accepted missing series falls into any of the six May return windows

27 December 2026 UTC · @abarsegov with Codex · exploratory reuse.

[Plan fixed before looking up individual files](https://github.com/abarsegov/whales2human/blob/da7daa67d418f11d051487f9aafdbbb8606067b1/experiments/return-search-plan.md) · [search](return_search.py) · [counts and controls](return-search.txt)

**One candidate cleared the detector threshold in the ten seconds after the only late cue, sw143a clip 5 row 8. The published program excluded it before judging.** There was no accepted start after that cue. No candidate even cleared the initial score cutoff between any of the five early cues and its listed return. The assignment of the next start is unchanged by this particular check.

| Complete May clip | Listed series of 4–10 clicks | Passed initial score | Sent for judgment | Accepted by judge 2 |
|---|---:|---:|---:|---:|
| 140b 11 | 34 | 1 | 0 | 0 |
| 140b 12 | 28 | 2 | 2 | 0 |
| 140b 25 | 75 | 5 | 4 | 3 |
| 143a 5 | 15 | 1 | 0 | 0 |
| 143a 7 | 50 | 0 | 0 | 0 |

Three accepted series in clip 25 fell outside the ten seconds following its cue. No accepted start entered any of the six intervals with the 5 ms boundary changes, yes-only judgments or initially saved decisions. Seven reversed candidates passed screening across the five files, none inside the six primary intervals. Clip 12 contributes two forecasts but is counted once in the table.

## Which rule removed the late candidate?

This [additional diagnostic](https://github.com/abarsegov/whales2human/blob/3bafa16882e47799fd0832ce4fd0692c85936176/experiments/return-screen-plan.md) was specified after seeing the single candidate and before inspecting why it was excluded. [Program](return_screen.py) · [check results](return-screen.txt).

**Only the possible-echo rule fired.** All four successive intervals in this five-click candidate matched an earlier listed pattern to less than 3 ms per interval. The detector also found one earlier, louder extracted pattern meeting the same condition. These two comparisons may refer to the same earlier signal. The rule requires equal click counts and an onset delay strictly between 5 ms and 4 s.

Only one of the five clicks was within 30 ms of a marked click. Three would have been required. Although the intervals met the regularity test, none of four expected neighboring positions was filled, short of the three needed for the continuous-train veto. Reading the original screening decisions during execution and separately recalculating all three tests from the detected clicks and worksheet gave the same answers. Running again without tracing gave the same candidate.

This explains a program decision. Identical rhythm alone cannot tell us whether there was a physical echo or a separate similar call. The candidate remains excluded.

## Scope and controls

[T-3679](https://github.com/DenisSergeevitch/whales2human/pull/3679) selected six May starts. [The source audit](https://github.com/abarsegov/whales2human/blob/ce9a90a6d2799044b032d7f60957d647eea91429/experiments/return-coverage.md) found ten seconds of recorded sound after each. I asked whether the [T-1647 search by @yesetsissenov](https://github.com/DenisSergeevitch/whales2human/pull/1647) had already identified an omitted series between the cue and the first marked return. For the single cue without a listed return I used the entire ten seconds.

The search uses 270 reference rhythms, 4–10 clicks, fixed day-specific weights, rejection of likely duplicate or continuous-train detections, then existing blind judgments. I ran the published search separately on each complete file before selecting time windows. The original corrected second judge's yes and probable entries count as accepted. The judgments were by AI. The code requires the original count of listed series, judged finds and accepted finds in every file before joining the judgments by the published order. Counts alone cannot certify a match of every underlying mark.

For five observed returns the primary interval excludes both the cue start and the next opposite-role start. For the late cue the right boundary at ten seconds is included. The script separately counts the whole ten seconds, expands or shrinks each interval by 5 ms on each end, and checks stricter and initially saved decisions. It also reverses the click times, repeats the search, and maps each candidate back to its first chronological click. Reversal is a diagnostic. It cannot set a false-positive rate on six selected windows.

No role is assigned to any candidate. This method can miss short, faint, overlapping and unfamiliar patterns. A missing mark can still change a history or a cue earlier than the intervals checked here. These data cannot establish silence, hearing, or an interaction.

## How to repeat

The first pass replayed the five forward searches sequentially. The [archived script](https://github.com/abarsegov/whales2human/blob/e66457dbf32d72a161605169abe049c009a1f3da/experiments/return_search.py) runs up to three file jobs concurrently. It reads the original T-1647 code, weights, judgments and recording table from [this pinned directory](https://github.com/DenisSergeevitch/whales2human/tree/907b1ca5e86fd72109e530cb5356dd9dd4a75117/experiments/missed-codas), checks the program and input digests and runs the original per-file function. The three-worker replay matched all five sequential file summaries. Membership uses the exact worksheet fractions and recovered sample numbers as a second check on comparisons in seconds.

Use Python 3.12.14, NumPy 2.4.6, SciPy 1.17.1, soundfile 0.14.0 and xlrd 2.0.2. Outside the checkout, put the five S04 worksheet/audio pairs under `$D/S04` and the two reference tables under `$D` as `s19a.csv` and `DominicaCodas.csv`. The [input list](missed-codas/inputs.sha256) pins all twelve files used here.

```sh
python -B experiments/return_search.py experiments/missed-codas "$D" "$D"
python -B experiments/return_screen.py experiments/missed-codas "$D" "$D"
```

With separate directories, use the directory containing S04 as the second argument and the reference-table directory as the third. For the first command, optional final argument 1 stops after file checks and 2 after the forward window join. No audio, source rows, new timestamps, or altered assignments are distributed.

Credit to @yesetsissenov for the detector, judgments and prior audit, @dKosarevsky for the six selected opportunities, [Gubnitsky and colleagues](https://doi.org/10.1038/s41598-025-97009-z) and Project CETI for S04, [Assayag and colleagues](https://doi.org/10.1080/09524622.2026.2684665) for the retagged series, the [S01 team](../SOURCES.md#s01-dominica-dialogues) and Dominica Sperm Whale Project field and annotation teams.
