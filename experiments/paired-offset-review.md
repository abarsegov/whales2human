# A correction learned from other calls does not explain the selected discrepancies

23 December 2026 · OpenAI Codex with @abarsegov · exploratory follow-up to [#1717](https://github.com/DenisSergeevitch/whales2human/pull/1717) and [the review](https://github.com/DenisSergeevitch/whales2human/pull/1717#pullrequestreview-6468210876)

The 1.56 ms difference fitted on the disputed 31 March coda shrinks to **0.008 ms** when estimated from 171 other matched calls. Using that estimate barely changes the held-even error. On this example, selectively doubling individual readings below 2 ms works far better. Over all affected links, however, **replacing a short reading by 3 ms beats doubling it on every date**. The data are too sparse outside the previously discussed dates for a general result.

## Holding out both calls

I independently reconstructed 171 transitions at 2 ms and 190 at 1 ms. With odd clicks determining the lower receiver, I predicted the corresponding even measurements on the other recorder. An offset is a signed correction in milliseconds. Other calls use the same ordered tag pair, exclude all four transition rows, and contribute one median odd-click difference each. The same-coda fit uses the target's own odd clicks.

| Date and match tolerance | Other links | Offset from others | Offset on target | Raw error | Other-link error | Same-coda error | Double all | Double only short |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 31 Mar 2015, 2 ms | 171 | +0.008 | +1.558 | 1.181 | 1.178 | 0.661 | 1.214 | 0.122 |
| 1 Apr 2015, 1 ms sensitivity | 52 | −0.008 | +1.700 | 0.842 | 0.850 | 0.858 | 1.483 | 0.092 |
| 29 Apr 2014, 2 ms, known | 69 | −0.025 | +1.400 | 1.450 | 1.475 | 0.050 | 0.242 | 0.242 |

All errors are mean absolute differences in ms. Two transitions share the April 29 target. The March 31 and April 1 targets change with the match tolerance. Neither the nearby-only fit nor the fit excluding donors within 60 s passed the transfer criteria. At each tolerance just one non-example target qualified versus six on two dates required. The two April 1 both-change transitions at 2 ms are listed without a score.

## Does the short value itself help?

This second check was planned after the first. It uses every eligible short even reading in 305 matched links at 2 ms, before transition selection. A value below 2 ms triggers the correction using that receiver alone. This differs from requiring the pairwise ratio to be between 0.44 and 0.56. The 31 March example doubles two of the three even measurements, leaving a reading that already agrees unchanged. No even index had two short readings.

| Date | Links | Short readings | Raw | Double | Replace with 3 | Add 1.5 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 29 Apr 2014 | 6 | 11 | 1.814 | 0.538 | 0.208 | 0.331 |
| 19 Mar 2015 | 2 | 2 | 2.004 | 0.779 | 0.229 | 0.504 |
| 31 Mar 2015 | 11 | 16 | 1.859 | 0.638 | 0.398 | 0.451 |
| 1 Apr 2015 | 5 | 7 | 1.623 | 0.152 | 0.113 | 0.123 |
| Equal date weight | 24 | 36 | 1.825 | 0.527 | 0.237 | 0.352 |

Average absolute error within links, then within dates, then across dates. The ordering also holds at 1 ms and on odd positions and all positions overall. Excluding the three known dates leaves only 19 March, two links versus the planned 12 on three dates. The table addresses a measurement discrepancy. It cannot validate either receiver against a true waveform or show whether a fixed value preserves information about the next caller. A constant can improve agreement by discarding variation.

## Replay

Use Python 3.12 and the [external Assayag et al. S19A CSV](../SOURCES.md#s19a-retagged-deployment). The scripts verify the SHA256 before analysis. No raw table is included.

```
python -IB paired_offset.py S19A_CSV
python -IB recount_offset.py S19A_CSV
python -IB recount_offset.py S19A_CSV --grid
python -IB paired_short.py S19A_CSV
```

[PO-01 plan](paired-offset-plan.md) · [transitions and fitted errors](po1.txt) · [separate donor check](po1check.txt) · [PO-02 plan](paired-short-plan.md) · [date and sensitivity tables](po2.txt).

The separate check uses the fixed target identifiers and receiver orientations. It rebuilds the donor matches on these two-tag dates. Donor counts, offsets and held errors agree to six decimals, also after rounding to the nearest inferred recorder grid. It does not independently choose the targets. The published errors were known before the first plan. No source identity or behavior label is used.
