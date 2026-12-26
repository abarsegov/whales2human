# Six hypothetical credit changes can clear the April clock checks

26 December 2026 · @abarsegov with OpenAI Codex. Exploratory instrument audit following [#979](https://github.com/DenisSergeevitch/whales2human/pull/979) by @lemonleks, using @ifgolubev's [#208](https://github.com/DenisSergeevitch/whales2human/pull/208) plan. [Initial registration](april-anchors-plan.md) · [bounds and a witness](april-anchors.txt) · [post hoc reversal plan](april-reversal-plan.md) · [reversal counts](april-reversal.txt).

**The missing piece of the [earlier audit](https://github.com/DenisSergeevitch/whales2human/pull/979#issuecomment-7922394572) was whether any resolution of 37 double credits could get the tags through step 1 on 29 April 2014.** The answer is yes with six changes, and no with five or fewer. This is a sensitivity result. Retain the original assignments and the failed development verdict. No replies were scored.

## Z119-01 to Z119-05 · How many timing anchors are possible?

The same 69 matched calls remain with and without the hour amendment. Six are credited only to the first wearer, 15 only to the second, 11 to neither, and 37 to both. Keep the first 32 labels. For each double credit either leave the caller unresolved or assign it to one of the two wearers. These three choices describe a hypothetical correction budget, without suggesting that any new assignment is true.

An anchor pairs two shared calls credited in opposite directions within ten seconds. Each call chooses its nearest opposite, ties earlier. A mutual choice counts once. For each call let Δ be its second-tag onset minus its first-tag onset. For two opposite credits, [Δ(A) − Δ(B)] / 2 estimates travel time. The plan requires ten anchors before checking that at least 90% of these estimates exceed −0.5 ms. The fitted clock must also give ranges compatible with the depth difference in at least 95% of checked calls.

| Quantity | Without order screen | With order screen |
|---|---:|---:|
| Assignments with ≥10 anchors | 443,990,022,058,808,164 | 443,990,022,058,808,164 |
| Fewest changes for ≥10 | 6 | 6 |
| Assignments at that minimum | 312 | 312 |
| Most anchors at any budget | 34 | 34 |
| Most call-disjoint anchors at any budget | 18 | 18 |

There are 450,283,905,890,997,363 possible assignments. The last two rows are separate maxima. The call-disjoint count is a diagnostic only. The order check always uses the full anchor set. The earlier maxima for zero, one, two or three changes are reproduced at 5, 5, 6 and 7.

The first six-change witness in the registered order gives ten anchors from 12 distinct calls. One call appears five times and only three anchors can be chosen without repeating a call. All ten pass order. 26 of 27 checked ranges pass depth, with none missing. Thus the lower bound of six for the anchor requirement is attained for the whole first step.

### Why the count is tractable

All disputed calls fall in five groups of 7, 5, 6, 2 and 17 marks, separated from the fixed credits and one another by more than ten seconds. All five existing anchors share a call. No disputed call can make an anchor with a fixed one. Pairing without reuse therefore gives an upper bound of 1 + 3 + 2 + 3 + 1 + 8 = 18, reached by a verified assignment.

[One program](anchor_milp.py) encodes the two possible credits, every forced nearest choice, their union and an optional matching by binary variables. [A separate calculation](april_anchors.py) counts complete assignments without relying on that solver. For a proposed pair it suffices to know its two labels and the labels of marks preferred by either member. Count that pair as soon as the last required label is read. Carry forward only labels still needed for a future decision. At most six past labels are needed here. The recursion tabulates changes, anchors and order failures, and its counts sum to 3³⁷. Both methods agree with the original builder on the reported witnesses.

## Z119-06 · Do the two screens tell the directions apart?

**All 312 minimum-change assignments pass both checks.** Group them into 156 pairs by reversing every newly assigned caller while preserving the original single credits. Both assignments pass in all 156 pairs. Each time the clock and pressure checks are recomputed. There is no independent caller verification in this exercise.

* **Order.** There are 59 possible pairs of disputed calls within ten seconds. For each, the absolute half-difference of the delays is at most 0.2 ms. It is exactly zero for 19 pairs. Whichever direction is assigned, each new anchor clears the −0.5 ms cutoff. The fixed five already pass. This explains why the order requirement never reduces the count. Exact decimal and binary floating point agree on the disputed edges. None of the 69 pairs of full gap sequences is identical between tags. The small half-differences alone cannot tell us how the annotators obtained these times.
* **Pressure.** All 27 checks pass in eight assignments, and 26 of 27 pass in the other 304. The single failure, when present, always concerns an unchanged credit. No fitted per-file clocks were used. Requiring strictly positive decimal half-differences in 90% of anchors leaves 23 assignments. Dropping the 5 m allowance from the range check while retaining the 2% term and 95% cutoff leaves none. These are stress tests only. They do not calibrate the sensors or supply better thresholds.
* **Call reuse.** The ten anchors allow at most three call-disjoint pairs for 154 assignments and four for the other 158. To add five anchors with six changes, the six must be together. Each call can choose only one nearest opposite. Following those arrows from a connected set eventually reaches a mutual pair, because edge lengths cannot increase on a cycle and distinct distances prevent longer cycles here. Thus k changed calls in one connected group add at most k−1 undirected edges. Enumerating all time-connected six-call subsets and all 64 orientations recovered the same 312 assignments.

**Rounding check.** No ten-second boundary ties or neighbor ranking changes occurred. On the five unmodified anchors both number formats give five order passes. Only if one artificially reverses the *existing* directions, outside this search, a boundary value of exactly −0.5 ms becomes about −0.49999999987449 ms in floating point. This changes none of the reported assignments.

An apparent clock pass on this date cannot identify whose click reached whom. The other development pairs still fall short under the earlier upper bounds, so no two-date listener test is possible by repairing double credits alone. A decisive next observation would be a separately verified emitter or a direct-arrival measurement capable of separating the candidate directions within a timing group, alongside an independent clock calibration. The optimization never supplies such information.

## Replay

Python 3.12, NumPy 2.3.5, SciPy 1.16.3. Set TABLE to the [retagged S19A CSV](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv) by Maor Assayag, Shane Gero, Orr Paradise and Roee Diamant with the Dominica Sperm Whale Project. Set PRESSURE to the directory holding `sw14_119aprh10.mat` and `sw14_119bprh10.mat` from [S06 v2](https://doi.org/10.17632/msvscjgtfp.2), Ellen Jacobs et al., [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The program checks the upstream builder, manifest and all three source files. Source rows and hypothetical credit lists are kept out of the output.

```sh
set -eu
P=$(mktemp -d)
python -IB experiments/april_reversal.py all "$TABLE" "$PRESSURE" > "$P/reversal.txt"
diff -u experiments/april-reversal.txt "$P/reversal.txt"
```

[The reversal program](april_reversal.py) first runs the [anchor optimization](april_anchors.py) and checks the entire [first transcript](april-anchors.txt) before computing the second. Run the optimization directly with the same arguments to see the first transcript. The [step 1 builder](own_tag_reply.py) and [manifest](own-tag-reply-run.sha256) come from the parent project. The relevant parser and clock code agree with the earlier study at [aba961f2](https://github.com/lemonleks/whales2human/blob/aba961f25f65e836f672305bb85aa4622c6025b7/experiments/own_tag_reply.py).
