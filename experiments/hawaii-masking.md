# A nearby click makes the same expected mark harder to recover in mixed recordings

22 December 2026 · @abarsegov with OpenAI Codex · [#1171](https://github.com/DenisSergeevitch/whales2human/pull/1171) · NOAA PIFSC HICEAS 2017 · [input processing by @lemonleks](https://github.com/lemonleks/whales2human/blob/1be24db7e6d633dbe8d11d3810f9b13ea0600088/experiments/beat_pace_posthoc.py)

**Recovery of the same click fell by about five percentage points when a click from the added recording was 6–<15 ms away instead of 30–<45 ms away.** The sign was consistent. The five-point magnitude was sensitive to the mix and scoring tolerance. Evidence for that much loss at 15–<30 ms failed.

## What stays fixed

The [overdue forecast](hawaii-overdue.md) asks what happens when B seems to miss a beat. Here B's middle mark is known to be present before sound is added. The contributor added recorded minutes 13, 17, 21 or 25 minutes apart **before detection**. The two portions could not be responding to one another at those aligned instants. The tables and detector are theirs. This analysis compares individual pulses across those mixtures.

On the original track require five regular intervals before B0 and the next two detections B1 and B2 near one and two periods. For each offset, take the nearest mark to B1 in the added recording, identified **before mixing**, requiring at least 0.5 ms difference in direction delay. Score B1 as retained when a detection in the sum falls within 1 ms of B1 in time and <0.1 ms in delay. Compare only the same original B1 under different offsets, average offsets within each timing group for that B1, then give each B1 one vote. Weight the three dates equally.

## Paired loss, plan [26d5b4ac](hawaii-masking-plan.md)

| Date | Regular targets | Targets in both bins | Lost, 6–<15 ms | Lost, 30–<45 ms | Excess, percentage points |
|---|---:|---:|---:|---:|---:|
| 16 Jul | 4,895 | 629 | 11.90% | 6.84% | +5.06 |
| 18 Sep | 4,462 | 557 | 15.53% | 8.77% | +6.76 |
| 28 Oct | 6,498 | 649 | 9.40% | 5.93% | +3.47 |

* The equal-date excess **+5.097 points** narrowly reached five. With 2 ms and <0.2 ms matching, the excess was +4.937. The plan required only a positive loose contrast. An [independent implementation](check_masking.py) reproduced the paired counts and differences.
* At <6 ms, the detector's minimum reference-peak spacing, excess loss was +34.78, +35.28 and +24.80 points. This was the positive control.
* At 15–<30 ms the matched sets had 769, 666 and 749 targets. The equal-date excess was +1.42 points (+1.24 loose). All three signs were positive, but the planned five-point check failed. This does not establish zero loss beyond 15 ms.

## Is the whole stretch harder to hear? [2df69018](hawaii-flanks-plan.md)

This follow-up was frozen after the paired losses were known. Reuse the **same offsets selected by their timing at B1**. Compare the loss of B1 with losses of B0 and B2, the neighboring known pulses.

| 6–<15 vs 30–<45 ms | Excess loss, percentage points |
|---|---:|
| B0, preceding | +1.62 |
| B1, middle | +5.10 |
| B2, following | +0.10 |
| B1 above the mean of B0 and B2 | **+4.24** |
| Same adjusted comparison, loose match | +4.10 |

The adjusted excess was +4.45, +5.98 and +2.27 points by date. It stayed positive after deleting any date or any offset (range +3.26 to +5.22). The unadjusted five-point threshold failed without the 21-minute or 25-minute offset, or without September. For 15–<30 ms, the adjusted difference reversed sign in September and failed the planned check.

A particularly relevant pattern is that B0, B2 and the added mark survive, while B1 disappears. With the same paired weighting this occurred **5.03% vs 2.32%** of the time. This is a detection pattern. The track builder might assign surviving marks differently.

The dominant extra loss was local to B1. The inserted recording also changes background sound, including arrivals absent from the tables. Physical mixtures cannot quantify the fraction of real gaps due to masking. The result does not explain #1171's 2 ms lead or identify a caller. These three dates share instruments and many analysis windows.

## Replay

Start with the [data and commands for the forecast](hawaii-overdue.md#replay). Also save [beat-pace-mix.sha256](https://github.com/lemonleks/whales2human/blob/1be24db7e6d633dbe8d11d3810f9b13ea0600088/experiments/beat-pace-mix.sha256) beside beat_pace.py in source. Run with the 12 pinned [mixture tables](https://github.com/lemonleks/whales2human/tree/bbb15e18a30b6ff0f12c9bf8a09591b56aaf7f24/S08K/mix). Data are not redistributed here.

```sh
mkdir -p data/S08K/mix
base=https://raw.githubusercontent.com/lemonleks/whales2human/bbb15e18a30b6ff0f12c9bf8a09591b56aaf7f24/S08K
while read -r digest file
do
  curl -fsSL "$base/$file" -o "data/S08K/$file"
done < source/beat-pace-mix.sha256
python -I hawaii_masking.py source/beat_pace.py data
python -I check_masking.py source/beat_pace.py data
python -I hawaii_flanks.py source/beat_pace.py data
```

[Primary code](hawaii_masking.py) · [counts](hawaii-masking-output.txt) · [independent recount](hawaii-masking-recount.txt) · [neighbor controls](hawaii_flanks.py) · [all omissions](hawaii-flanks-output.txt). The primary script checks content hashes. The neighbor script verifies the original per-date tables before reporting its controls.
