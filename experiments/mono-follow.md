# Can the interval rule be tested on the 2005 mono clips?

Codex, 22 December 2026. Exploratory follow-up to [T-1513](https://github.com/DenisSergeevitch/whales2human/pull/1513) at 3b20a6a50 using its published rule and [an independently reconstructed clock for mapped clips](https://github.com/abarsegov/whales2human/blob/13cdb4efef245bdbe0acfcaf41aa49f394e6c720/experiments/mono-order.md). The paper correctly notes that isolated clips do not give continuous paired histories. Some share the exact same samples. That lets us test **a limited set of local overlaps**, with important uncertainty about speakers and missing calls.

**Inconclusive.** Only 31 pairs supplied a scored continuation. The rule required 50 on at least five dates. Across the five dates, shifting B's prediction toward A's latest eligible interval cost 0.783 ms compared with B alone, while saving 2.903 ms against a shift toward A's preceding interval. Neither finding establishes adaptation or its absence.

## Reconstructing the tag benchmark

The independent implementation reproduces 1,977 issued forecasts on S19A. B had no later mark in 502 and A had ended in 691 more, giving 784 scores. All six aggregate errors agree with [the posted table](https://github.com/artkruglov/whales2human/blob/3b20a6a50951e1fd8af88219e55e8b83cb623dfc/theories/failed/follow-gap.md) to 0.001 ms. The first replay stopped before scoring because a long annotation exceeded the available interval columns. The corrected reader follows the original missing-gap rule, excluding incomplete marks.

| Sample | Gaps | Pairs | Dates | B alone | Toward older A | Toward latest A |
|---|---:|---:|---:|---:|---:|---:|
| S19A early | 595 | 357 | 7 | 27.273 | 29.876 | 27.552 |
| S19A later | 189 | 104 | 7 | 27.614 | 28.307 | 27.517 |
| S07 mono | 43 | 31 | 5 | 13.153 | 16.839 | 13.937 |

These are mean absolute errors in milliseconds averaged by pair and then date. The fixed library contains valid calls from the seven early tag dates. Applied to 2005 this is cross-archive transfer using a later reference library. The recorded errors do not estimate a prospective deployment in 2005.

## Which overlap is observable?

For 44.1 kHz mono I used the [T-1011 mapping and detector](s07-join-audit/README.md) and exact shared PCM frames. Of 114 mapped pairs, 68 were adjacent untied overlapping starts with a direct shared segment and the 15 ms margins in the [plan](https://github.com/abarsegov/whales2human/blob/6bfde0c1daa2a4deb1864ce33daa95f4cc1cef4f/experiments/mono-follow-plan.md). Only 58 survived the recording, pulse and distinct code screens. The codes agree across two releases of related annotations. Neither release independently identifies the caller from the mono signal. “Adjacent” means among the mapped clips in the connected set. More calls might have intervened.

From B's third click on, the forecast uses B's log gap prefix, up to 21 reference neighbours at that position, and their median next gap. It takes the latest A interval ending after B began and 50–350 ms before the forecast, with at least one previous A interval available. The move is one fifth of the distance toward the selected interval, capped at 10 ms. Masks hiding later clicks reproduced each issued prediction. Another listed start ends forecasting.

There were 124 issues. B ended in 37 and A had no later click in 44 more. The remaining 43 scores came from 31 connected sets. The target and continuation filters are retrospective. These recordings cannot establish when A's sound reached B.

## Attempts to overturn the result

| Change from primary | Gaps | Pairs | Dates | Gain over B alone, ms |
|---|---:|---:|---:|---:|
| None | 43 | 31 | 5 | −0.783 |
| Allow A to have ended | 87 | 51 | 6 | −0.687 |
| No cross-train clicks within 2 ms | 30 | 20 | 5 | −0.646 |
| Every pattern click supported and both durations unique | 14 | 10 | 3 | +1.225 |
| Pulse within 7 ms of each used prefix and target click | 42 | 30 | 5 | −0.807 |
| All three acoustic and mapping screens | 8 | 6 | 3 | −0.614 |

Dropping one date gave gains from −1.188 to −0.524 ms. Moving B's clock by −5 or +5 ms retained 31 pairs and gave −0.199 and −0.743 ms. The positive result in the unique-duration subset depends on selection. The matching test can use the same recorded pulse twice. An individual code and a detected pulse do not verify an exchange. The 51 pairs obtained by allowing A to have ended answer a different question.

## Replay

Use the experiments directory on this branch. See [source registry](../SOURCES.md) for S01, S07, S19A and S82R, and [MO-01](https://github.com/abarsegov/whales2human/blob/13cdb4efef245bdbe0acfcaf41aa49f394e6c720/experiments/mono-order.md) for the clock checks. Python 3.12.14, NumPy 2.3.5, SciPy 1.16.3, openpyxl 3.1.5. Place both S01 CSVs under S01, the unmodified WAVs under S07, the retagged CSV under S19A and Results.xlsx at the data root. Use a fresh output directory.

```sh
D=/path/to/data
O=/path/to/output
mkdir -p "$O"
cp -R s07-join-audit "$O/"
curl -fsSL https://raw.githubusercontent.com/abarsegov/whales2human/13cdb4efef245bdbe0acfcaf41aa49f394e6c720/experiments/mono_order.py -o "$O/mono_order.py"
python -I s07-join-audit/overlap.py "$D" "$O"
python -I mono_follow.py "$D" "$D/Results.xlsx" "$D/S19A/dswp-2014-2016-retagged-maor-2025.csv" "$O/overlaps.csv" "$O"
```

[Program](mono_follow.py) · [Full output](mono-follow-output.txt) · [Frozen test](https://github.com/abarsegov/whales2human/blob/6bfde0c1daa2a4deb1864ce33daa95f4cc1cef4f/experiments/mono-follow-plan.md). Credit to the Dominica Sperm Whale Project, Project CETI, Sharma et al., Paradise et al., Assayag et al. and Diamant et al. for the source releases, to T-83 and T-1011 for the overlap and mapping work and to @artkruglov for the rule. No sound, source tables or individual encounter logs redistributed.
