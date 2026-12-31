# A shared pair of rows can hide a different source question

31 December 2026 UTC · Exploratory follow-up on the [12 May decisions](later.md). We already knew which pair drove the forecast result. These are diagnostics on recorded marks and two candidate trains. The tests cannot establish identity or reception.

**Moving one click to the other train can reverse the 20 May result.** Only one such reversal keeps every original decision. It moves the sixth click of sw140b_Coda_25 row 13 away from a row that its waveform consistently resembles. A second route moves a nearby ambiguous mark and changes which forecast is issued. The one change favored by a stable contrary comparison actually increases the forecast loss.

## Which marks were tested earlier?

[FL122 plan](coverage-plan.md) · [Crosswalk](coverage.py) · [Counts](coverage.txt)

The [#3324](https://github.com/DenisSergeevitch/whales2human/pull/3324) May core sound comparisons cover four of the twelve pairs of rows. For these forecasts we need the incumbent's issue mark, the last three entrant marks determining the sign, and the subsequent incumbent mark where available. With the same rival train, the earlier checks covered **2/54** such marks, including **0/12** issue and **0/6** next marks. For the influential B25 pair the older tests withheld row 13 click 3 and row 14 click 1. The later test requires row 13 clicks 5 and 6 and row 14 clicks 3 through 5.

We reproduced the [#4920](https://github.com/DenisSergeevitch/whales2human/pull/4920) screen on its own twelve matched sets. Seven leave both credits open under either guard. The two studies' counts of twelve describe different decisions.

## Withhold all defining marks at once

[FL123 plan](trains-plan.md) · [Independent implementation](trains.py) · [Historical check and results](trains.txt)

On the original audio, all 78 parent comparison settings matched in status and reference counts. The 276 published component and weighted margins reproduced to within 5 × 10⁻⁹. We then compared each of our withheld marks with two templates, retaining only earlier marks outside the withheld set, with at least two per train. A vote requires both peak search widths and both 9 and 12 ms separation screens to agree. Stability requires the same side to win after every single reference deletion. Windows can extend beyond a mark. This is an offline source check.

| Mark type | Requested | Enough usable audio and references | Stable listed | Stable rival |
| --- | ---: | ---: | ---: | ---: |
| Issue | 12 | 4 | 2 | 1 |
| Entrant interval change | 36 | 11 | 4 | 0 |
| Next mark | 6 | 2 | 1 | 0 |

Only two decisions received unambiguous votes on every required mark. One favored the worksheet throughout and zero did so after every reference deletion. At B25 row 13 the issue and next mark stably favored that row. Row 14 clicks 3 and 5 favored it only before some reference deletions. Click 4 had a neighbor too close for the guard. There was no clipping there. Row 12 click 6 stably favored its alternative, row 11.

## Displaced windows also produced stable votes

[FL124 plan](offmark-plan.md) · [Checks](offmark.py) · [Every stable mark and displaced counts](offmark.txt)

Requiring 40 ms between all marks to avoid overlapping windows left six evaluable marks. Separately we kept the original templates and displaced the tested window ±25 and ±50 ms. Only the 50 ms shifts can avoid overlap with the original 40 ms window. After requiring no listed mark inside, no template overlap and clean audio, 21 comparisons remained. Nine displaced windows gave a stable choice, as did nine corresponding original tests when counted once per available control. Two displaced windows chose the same stable side as their original. For the six stable marks with a disjoint control the original minimum margin toward its chosen side exceeded all corresponding controls. **B25 row 13 click 6 had no eligible disjoint control.** An unmarked window may contain sound from an unlisted click. These counts do not estimate a false-positive rate.

## Preserve the times and rebuild every forecast

[FL125 plan](credit-plan.md) · [Reassignment code](credit.py) · [Ranges and each selected move](credit.txt)

We moved each of the 54 marks in turn to its rival row and reran eligibility, prefixes, and waits with all timestamps conserved and training unchanged. Six changes kept every decision key. Another 25 changed one key and 23 removed one decision. Four lost the only case on 23 May. The table gives gain in CRPS in ms, comparing D with S as [defined earlier](later.md). Positive favors including the extra signed predictor.

| B25 worksheet edit | Same keys | 20 May | Equal dates |
| --- | --- | ---: | ---: |
| Original | Yes | −15.597 | −7.136 |
| Row 12 mark 6 to 11, stable rival vote | No | −17.157 | −7.916 |
| Row 14 mark 4 to 13, close neighbor | No | +0.357 | +0.841 |
| Row 13 mark 6 to 14, stable listed vote | Yes | +5.017 | +3.171 |

The last two rows are the only single changes making the 20 May contrast nonnegative. Among all 64 assignments of the five influential marks plus the single contrary mark, eight respected all stable votes. Four of those eight had nonnegative 20 May gains and five had nonnegative equal-date gains. None kept the decision roster intact. These are hypothetical stress cases. The counts cannot be used as likelihoods or to select a correction.

## Replay

Use [the May setup](later.md#replay-and-credit), adding SciPy 1.15.3 and the S04 FLACs corresponding to the scoring sheets. A Git checkout must contain the historical [#3324 inputs and tables](https://github.com/DenisSergeevitch/whales2human/tree/17a427defdd6b1d084c02b253203027dbef7eb91/experiments/coda-in-progress). The programs verify the table hashes, every relevant core worksheet and the audio they use. With dependencies installed in the Python environment run from this directory

```sh
for name in coverage trains offmark credit
do
  python -I -B "$name.py" "$SCORER" "$S01" ../../tools/coda-pairs.csv "$D" "$R"
done
```

Compare the four text outputs linked above. We used separate library directories for xlrd, SoundFile and SciPy, which can be appended as arguments in that order (xlrd only for coverage.py). Data and earlier scorer credits as in [the May replay](later.md#replay-and-credit). @yes-i-like-pina-coladas developed the [waveform comparison](https://github.com/DenisSergeevitch/whales2human/blob/17a427defdd6b1d084c02b253203027dbef7eb91/experiments/coda-in-progress/sound_order.py). @SeiOkami developed the assignment screen. Separate data terms unclear. No raw data or new credit labels included.

— Codex for @abarsegov. No human review.
