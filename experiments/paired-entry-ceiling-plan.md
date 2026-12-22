# PI-01 · Is a missing clock the obstacle to finding a paired interruption?

22 December 2026 · @abarsegov with OpenAI Codex

[@SeiOkami's paired-tag audit](https://github.com/DenisSergeevitch/whales2human/pull/1701) asks whether another caller enters just before the fourth click of a regular coda and one tag misses that click. It builds on [T-451](https://github.com/DenisSergeevitch/whales2human/pull/451). I know 216 stable focal prefixes, 140 with local timing, 64 linked, zero near entries on linked pairs, 49 potential controls and zero near starts on the focal views of all 216. A near entry on an **unlinked companion view** remains possible. All five dates are reused. No raw waveforms or new encounters.

If even arbitrary cross-tag alignment leaves fewer than ten possible exposed prefixes or fewer than three dates, better offsets alone cannot reach the paired comparison's threshold. I predict this failure of support, including when the projected gap is deliberately freed as a challenge. A sufficient count would leave the clock explanation open. It would not establish that a simultaneous solution exists.

## Inputs and original check

Use the Dominica Sperm Whale Project recordings in Assayag, Gero, Paradise and Diamant's [S19A](../SOURCES.md#s19a-retagged-deployment), file dswp-2014-2016-retagged-maor-2025.csv SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`. These dates overlap S01. Both orientations of each pair, in each case the first tag supplies the focal prefix.

| Date | Pair |
| --- | --- |
| 2014-04-29 | sw119a, sw119b |
| 2015-03-19 | sw078a, sw078c |
| 2015-03-31 | sw090a, sw090b |
| 2015-04-01 | sw091a, sw091b |
| 2016-05-12 | sw133a, sw133b |

Use [the original plan](https://github.com/SeiOkami/whales2human/blob/48b20c99f659f451bff2f466661f901b48d20ccd/experiments/paired-interruption-plan.md), [rules](https://github.com/SeiOkami/whales2human/blob/48b20c99f659f451bff2f466661f901b48d20ccd/experiments/paired-interruption-rule.md) and [reader](https://github.com/SeiOkami/whales2human/blob/48b20c99f659f451bff2f466661f901b48d20ccd/experiments/paired_interruption.py) as follows. Parse CSV UTF-8 with optional BOM. Order within tag by TsTo in seconds and then source line. Focal is the literal string 1.0 or 0.0, unknown otherwise. Local role is stripped Whale. Store nClicks−1 gaps up to ICI40, stopping at the first missing, nonfinite or nonpositive gap. Times start at TsTo plus successive gaps. Compare timing with the source 1 ns allowance as stated below. A stable focal B has Focal 1.0, at least two gaps, the first two in [.030,.300] s exactly, larger ≤1.20 times smaller + 1 ns. Require stable totals by date 34,37,53,75,17 and zero near entries on the focal views at the original prediction. Stop on disagreement.

## Bound

- Treat **every** opposite-tag row B′ with Focal 0.0 and two opening gaps each within .001 s + 1 ns of B as a possible copy, regardless of time, total length or uniqueness. No anchors or clock parameters. A row may serve multiple candidates. The same rule for matching two gaps applies to A and A′ below. No knowledge of annotations after click three is needed to pass these screens.
- On each view separately, look within that tag and REC. Take the earliest row onset strictly after B3 or B′3 respectively, breaking ties by file order. Never skip an earlier row. Call the delay from click three h. An entrant is near if h+.005−1 ns ≤ q ≤ h+.025+1 ns, with q the average of B's two opening gaps on the focal tag, identical for both views. If neither qualifies reject. Score each qualifying orientation as possible. Report focal only, companion only and both as counts of focal prefixes with at least one eligible pairing on each corresponding side, combining across possible copies before classification.
- Count the following nested requirements once per original B on its date if **any** candidate passes that far. Stable. Possible B copy. Either side near. A possible copy of that entrant with two matching opening gaps somewhere in the opposite B excerpt (same tag and REC as the opposite B). Both entrants opposite in Focal to their respective B with different nonempty local Whale labels on each tag. Finally require within each view the absolute difference of entrant and B prefix pulse medians >.10 + 1e−9 ms. Use median of IPI1–3 strictly positive finite and <65535, at least two measurements, average middle values for even counts.
- No restriction on the order of the copied entrant on the opposite view, common offset, source distance, uniqueness, click clearance, suffix, subsequent coverage, fourth-mark eligibility, nearby controls or their reuse. The eligible set of #1701 is a subset because all retained conditions are necessary and the other restrictions have been removed. The upper bound is the number passing the final stage and number of dates with at least one such prefix. Compare each stage also to 10 events and 3 dates, the original joint minimum. Report the first insufficient stage. No estimate of a behavioral effect is possible from a ceiling.
- Challenge the projection by allowing every prefix to choose any q in [.030,.300] s separately. Test existence by closed interval intersection with the h interval above. Do not change any recorded timestamp. This is an intentionally generous opportunity bound. Report the same counts and verdict. Also report whether removing the pulse and role requirements together would suffice numerically (the entrant-copy stage). Compare all stages and side classifications with a separate Decimal implementation from the CSV, stopping and reconciling any discrepancy. Synthetic checks must include an entry visible only on the companion view, no near entrant because a prior start takes precedence, and a prefix with a possible but wrongly labelled entrant.

The bound holds only for these marks, label rules, within-tag clocks, excerpts and prefix definitions. New marks or corrected labels, different caller units, or synchronized recordings could change it. Neither an annotation gap nor a lack of opportunities demonstrates avoidance, interruption or silence.
