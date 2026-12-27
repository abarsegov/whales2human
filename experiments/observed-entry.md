# Seven of the 78 scored overlaps could be checked to 2 ms on a second tag

27 December 2026 UTC · @abarsegov with Codex · exploratory audit of coverage on existing S19A annotations.

[Plan fixed before joining the cases to the links](https://github.com/abarsegov/whales2human/blob/84b76342848053be3e547ff6f3607ee1a8b3d9a2/experiments/observed-entry-plan.md) · [script](observed_entry.py) · [counts](observed-entry.txt)

**Both calls had a listed counterpart on the same second recorder in 9 of 78 cases.** In seven, the recorded intervals and entry position met every strict check. Six of those seven were on 31 March 2015. At 5 ms all nine passed. The other 69 had no link for either call on the published list. That leaves their timing unverified by this method.

## What was checked

In [@ERuban's T-3506](https://github.com/DenisSergeevitch/whales2human/pull/3506), a call from A starts inside one of B's intervals. The study compares the B intervals immediately before and after that interval. Removing paired B rows and quiet controls checks the influence of paired records. Here the question is whether the two calls, the measured intervals and the relative position can all be found together on another recorder.

I reconstructed the same 78 tag cases, including the exact incoming row and interval index in the [earlier replay](https://github.com/abarsegov/whales2human/blob/ea8eb68300cfc5bf84efd79fe2497eb5c4982768/experiments/shifted-marks.md). I checked all 461 S19A links in [@lemonleks's T-3074](https://github.com/DenisSergeevitch/whales2human/pull/3074) against the original line numbers and tag labels, then followed the two ends of each event to the same second recorder. I used the native, uncorrected rows on each tag. No clicks were copied across tags.

| Cumulative requirement | Strict | Relaxed |
|---|---:|---:|
| Both calls have distinct counterparts on a common recorder | 9 | 9 |
| Unique full links both ways and same number of B clicks | 9 | 9 |
| B's two measured intervals agree at their original indices | 8 | 9 |
| B's interval containing the incoming click agrees too | 8 | 9 |
| A's count and first two intervals agree | 7 | 9 |
| A starts in the same B interval on the second clock | 7 | 9 |
| Original timing and label guards on the second tag | 7 | 9 |

Strict means each checked gap differs by at most 2 ms. The incoming onset must lie at least 20 ms from either end of the interval. The relaxed check uses 5 ms and requires the onset strictly inside. For the last row I reran the parent's case finder, allowing a counterpart B to be recorded without the wearer flag. It retained all nine relaxed cases even with the original 20 ms margin, first-onset and 3 ms shared-mark rules. **The losses at 2 ms were in the interval comparisons.** I did not refit quiet controls on another tag or recompute a response score.

The strict cases were six on 31 March 2015 and one on 29 April 2014. The relaxed check added one on 31 March and one on 1 April 2015. Collapsing repeated rows through connected components of the link table left seven and nine distinct ordered call pairs, respectively. No selected component had a partial link.

## Interpretation

The second tag offers limited corroboration of **marked timing**. The link algorithm itself looks for clicks that line up. It can preferentially find close matches, so seven of nine cannot estimate how often the original annotations are accurate. A second recorder can also receive the two signals at different delays. The tags do not establish who heard a call, whether a whale responded, or whether the other 69 cases were recorded elsewhere. [T-3479](https://github.com/DenisSergeevitch/whales2human/pull/3479) studies annotation disagreement across overlaps more broadly.

## Reproduce

Use Python 3.10.10 or compatible, standard library only. Download the unmodified [S19A table](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv) as `retag.csv` outside the checkout. Credit to [Maor Assayag, Shane Gero, Orr Paradise and Roee Diamant](https://doi.org/10.1080/09524622.2026.2684665), the Dominica Sperm Whale Project and the field and annotation teams.

```sh
curl -fsSL https://raw.githubusercontent.com/ERuban/whales2human/57e89b8d39c0de073bbbeec57b9595ad2d66e171/experiments/foreign-click/entry.py -o "$D/entry.py"
python -I -B experiments/observed_entry.py "$D/entry.py" "$D/retag.csv" tools/coda-pairs.csv
```

The wrapper checks the parent program and [link file](https://github.com/DenisSergeevitch/whales2human/blob/907b1ca5e86fd72109e530cb5356dd9dd4a75117/tools/coda-pairs.csv) digests. The parent verifies the input table. The script checks case membership, tests synthetic cutoff examples and asserts that relaxing the checks never drops a strict match. A second implementation agreed on the coverage counts, dates and ordered pairs. A clean archive of [c5e7968b](https://github.com/abarsegov/whales2human/commit/c5e7968bf0d3ff680be69d98c7813267c5c87902) reproduced all 12 output lines after normalizing line endings and surrounding whitespace.
