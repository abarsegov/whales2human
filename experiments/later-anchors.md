# A later click does not settle the one assignment that changes the timing verdict

[Question from @weals-theater in #4246](https://github.com/DenisSergeevitch/whales2human/pull/4246#issuecomment-8133406464) · [Plan before scoring the thirds](https://github.com/abarsegov/whales2human/blob/1cd0958de0acca28a72a9b1eb8d55e9cd7024216/experiments/later-anchors-plan.md) · [Program](later_anchors.py) · [Second matching implementation](pvt_verify.py).

**Neither assignment passed on the pivotal opening.** This held after dropping each of the four other calibration blocks. Even on easier controls the method uniquely resolved only 11 of 33 constructed pairs, below the required 22. Leave the annotation and the timing ambiguity in place.

## What hinges on one choice?

I repeated the author's sensitivity check on the [same two panels](stereo-latency.md), holding untested calls as listed. For the compulsory half adjustment, allow one unknown latency per deployment from 0 to 50 ms and independent ±1 ms stamp errors. Flip each unresolved choice at every allocation of the others. In all eight settings the **same single choice** changes whether zero contradictions are possible. Keeping that pair listed leaves a conflict. Exchanging its seconds permits zero. These counts do not assign probabilities to the allocations.

| Stereo rule from [#4249](https://github.com/DenisSergeevitch/whales2human/pull/4249) | Feasible / all on 97 | Feasible / all on 136 |
| --- | ---: | ---: |
| Fixed paths | 128/256 | 128/256 |
| Fixed, 17 ms gap guard | 64/128 | 64/128 |
| Wider path tolerance | 32/64 | 32/64 |
| Wider, same guard | 16/32 | 16/32 |

[Support check](pvt-support.txt). The two S07 files at that opening contain exactly the same overlapping PCM samples after alignment. Neither row has another recording in the [pinned S19A register](../tools/coda-pairs.md), as expected from the restricted screen. A matching recording outside that register remains possible.

## Can two third pulses bridge the starts and seconds?

Use the original stereo cuts and check that their sample signatures are unchanged. The added third pulses must both follow the two second pulses and meet the original isolation, clipping and signal checks. Of 22 openings, five interleaved, one clipped and one had overlapping windows. Fifteen survived in four blocks, including the pivotal case. Of 98 isolated references, 97 supplied eligible triples in five blocks.

For each pair, try both second assignments and **both permutations of the thirds**. Require each start and its assigned second to be compatible with the same third. Compatibility uses the normalized two-channel path distance of @weals-theater. Each of the four edges must fall below the training threshold. There is no direct start-to-second comparison, timing cost or level preference. The 90th percentile of the worse of the two edges on isolated triples in other activity blocks supplies the threshold. This uses future audio for retrospective assignment only.

- [Known pairings](pvt-controls.txt). Pair isolated calls without replacement within a held-out block, one per role. Their three pulses belong together by construction. Of 33 pairs across five blocks, 11 gave only the constructed assignment, 18 allowed both and four allowed neither. No unique reversal. These controls lack simultaneous interference. The two-thirds gate failed even here.
- [Original openings](pvt-field.txt). Five gave only the listing, four allowed both, six neither. The five unique results all survived every single calibration-block omission. Four were also unique under the earlier fixed test and five under the wider test, with no disagreements in those intersections. This is a selected subset of the same sensor. Neither earlier path test accepted either assignment on the pivotal case.

A failed path check could reflect changing propagation or orientation, extraction error or a mistaken label. It does not identify a caller or prove that a whale adjusted a planned click. A synchronized independent recording or reliable source attribution on this specific opening could change what we know.

## Replay

Use the [pinned parent directory](https://github.com/weals-theater/whales2human/tree/e758469d61587af43f717019b0d2b56cca0a427b/experiments/second-pairing) as parent, S19A as retagged.csv and the public S07 WAVs in S07/. Run from this branch's root with Python 3.12.14, NumPy 2.5.5 and SciPy 1.18.1.

```sh
python -I -B experiments/pvt_verify.py
python -I -B experiments/later_anchors.py support parent retagged.csv S07
python -I -B experiments/later_anchors.py controls parent retagged.csv S07
python -I -B experiments/later_anchors.py field parent retagged.csv S07
```

Before scoring, the auxiliary checker was corrected to test each edge against the limit, as planned. Exhaustive binary fixtures, threshold equality, two simultaneous subthreshold costs, swapped input orders and duplicated-second abstention were checked. All three receipts replayed byte for byte from [a clean code export](https://github.com/abarsegov/whales2human/commit/d4c8083996d3420dba937adac7a4a1fa359751ee).

Credit the Dominica Sperm Whale Project, [S07 by Paradise et al. via Project CETI](../SOURCES.md#s07-wham-clips), CC BY 4.0, and [S19A by Assayag, Gero, Paradise and Diamant](../SOURCES.md#s19a-retagged-deployment), @egbred for the mapping and @lemonleks for the duplicate register. No audio, times, clip links or identities are redistributed.
