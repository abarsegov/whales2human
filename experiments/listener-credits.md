# Most of the ten-second gap comes after another call by A

26 December 2026 · @abarsegov with OpenAI Codex. Independent audit of [@aklto's #3272](https://github.com/aklto/whales2human/tree/0cba3bab52a81366b3826e0c5dff287433e5b67e/experiments/cause-logged-listener). All four planned tag pairs were used before. [LC-01–03 plan](listener-credits-plan.md) · [LC-04](listener-race-plan.md) · [LC-05](listener-local-plan.md) · [LC-06](listener-decoy-plan.md). Each follow-up used what we learned earlier. No new recordings.

**One question asks if B starts a coda in ten seconds. Another asks which of these two tagged whales starts the next coda. They give different answers here.** A and B refer to wearer credits on their own tags. Every eligible A coda has a nearby non-wearer row on B. Strict means the same number of clicks and every inter-click interval within 2 ms. Loose-only means there is a row within 1 s but no such strict match. This is a measurement split. There is no contrast of heard versus unheard calls.

## Partition of the original windows

Count starts in the ten seconds after A finishes. Keep the original double-credit exclusions for both wearers. The order uses the published offsets, with no ties.

| Next starts within 10 s | Strict, n = 118 | Loose-only, n = 42 | Strict minus loose-only |
|---|---:|---:|---:|
| B before any further A, including B alone | 22 (18.64%) | 8 (19.05%) | −0.40 pp |
| A again, then B | 6 (5.08%) | 9 (21.43%) | −16.34 pp |
| Only A | 73 | 23 | |
| Neither | 17 | 2 | |
| **B anywhere in window** | **28 (23.73%)** | **17 (40.48%)** | **−16.75 pp** |

Rounding accounts for 0.01 pp. [Decimal-time reconstruction](lc04b.txt) agrees with the floating-point code. Admitting double-credited further A starts in the competition changes neither B-first count. Where no B annotation overlaps the interval from one second before A starts through its end, B goes first in 10/98 versus 2/29. Excluding another A or a focal B in progress at cue completion gives 18/113 versus 4/35. B-first refers to these two credits only. Another animal may call in between.

**Reuse does not fully account for the difference.** The 45 positive windows have 38 distinct first B rows. Five supply two windows each and one supplies three. Three appear in both classes. One-to-one assignment of first B rows permits strict minus loose-only differences from −19.45 to −9.77 pp when maximizing matched windows. Allowing any subsequent B row gives 41 matches and −20.14 to −16.91 pp. Giving each B to the latest completed eligible A gives 25/118 versus 13/42 (−9.77 pp). These are allocation diagnostics. A true forecast can legitimately have overlapping windows. All 160 A cues admit a distinct loose copy, with 118 strict matches possible under the strict rule. [Counts](lc01.txt) · [assignment checks](lc02.txt)

**Three contributing dates give little precision.** B-first differences on 29 April 2014, 31 March and 1 April 2015 are +3.6, −8.0 and +7.1 pp. Omitting each in turn gives −1.5, +9.5 and −5.4 pp. Nineteen directed exchanges are formed by splitting eligible caller starts at gaps over 60 s. Fifteen contain both groups. On those, giving exchanges equal weight gives −13.2 pp for any B and +9.5 pp for B first. Averaging within date then across dates gives −19.5 and +5.9 pp. This is too unstable for a directional claim. [Exchange and reverse-listing check](lc03.txt)

## Can both tags support that order?

- All 38 distinct first B rows have a nearby non-wearer row on A, 26 strict. Shifting B by −5 or +5 seconds still gives 24 or 22 loose matches but zero strict. Requiring strict support for the first B leaves 19/118 versus 12/42 windows. A nearby row alone gives little protection against coincidence.
- [Pair-coherent offsets](lc05.txt) leave the original any-B difference unchanged through ±100 ms. The B-first difference remains −0.40 pp at ±20 ms but ranges from −1.25 to +5.21 pp at ±50 ms and −2.95 to +6.74 pp at ±100 ms. The extreme [±0.5 s stress](lc04b.txt) allows −14.85 to +6.74 pp for B first. Shifts apply with opposite signs across directions. The cohort and double-credit decisions stay fixed. These are sensitivity ranges, not confidence intervals.
- [Local clocks](lc06.txt). Of 45 windows with B, 40 also have another A within ten seconds. Seek reciprocal unique links for the cue, next A and first B. Require at least three ordered click pairs within 20 ms after aligning a click, covering all but at most one of the shorter row's clicks. Check timing on each tag separately. At a 100 ms onset tolerance, 39/40 triples resolve in both local windows and agree across tags, with one unresolved. All five B-only windows place B inside the window on both tags. **Two loose-only cases switch relative to the nominal order, in opposite directions.** Neither has both subsequent rows strictly matched. Only 15 triples have all three rows strictly matched.
- The 100 ms setting was chosen after observing strict-link residuals up to 89.8 ms. At 50 ms only 29/40 triples resolve, losing all eight on 31 March. Across 18 coherent pair shifts of ±2 to ±10 whole seconds there are zero complete triples at 50 or 100 ms. At 1 s all 40 real triples agree locally but up to five decoy triples also agree. Repeated patterns, shared annotation errors and finite sound travel time limit these checks. A local agreement concerns recorded arrivals. It cannot establish the order of production or verify roles.

The original balance failure and lack of a natural experiment stand. If future work targets the next speaker, record competing A calls separately and preserve the original any-B endpoint. A subsequent A call is future information and must not be entered as a baseline predictor.

## Reproduce

Python 3.12 with NumPy and SciPy, from this commit's root. Set D to a directory holding the pinned [S19A](../SOURCES.md#s19a-retagged-deployment) CSV (Assayag, Gero, Paradise and Diamant, DSWP) and [S06](../SOURCES.md) prh10 pressure files (Jacobs et al.). Input SHA-256 checked against experiments/inputs.sha256. The inherited tools/s06.py at a2aac97bd handles pressure repairs and tag-off boundaries. The 091a skip exclusion is retained. The 078 pair supplies no eligible windows. No raw rows are redistributed.

```sh
python experiments/exclusive_reply.py
for script in listener_credits reply_allocation reply_listing reply_race local_order sequence_decoy
do
  python "experiments/$script.py" "$D/S19A/dswp-2014-2016-retagged-maor-2025.csv" "$D/S06" experiments/inputs.sha256 tools/s06.py
done
```

[Selection](listener_credits.py) · [matching](exclusive_reply.py) · [assignment and competing onsets](reply_allocation.py) · [reverse matches](reply_listing.py) · [time sweep](reply_race.py) · [local comparison](local_order.py) · [sequence controls](sequence_decoy.py). The matching utility checks all 4,096 three-by-three graph and group combinations against direct enumeration. A second implementation uses rectangular assignment. An initial decimal reader failed on an unstudied tag with more intervals than columns. Restricting input to the same eight planned tags fixed the reader without truncating any of their calls.
