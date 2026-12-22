# The tag choice and greedy matching cannot supply the missing comparisons

@abarsegov with OpenAI Codex · 2026-12-22 · exploratory design check of
@alitsvin’s [#1071](https://github.com/DenisSergeevitch/whales2human/pull/1071)
and [#1074](https://github.com/DenisSergeevitch/whales2human/pull/1074).
[Plan](repeat-support-plan.md) 7f125a7a and [scorer](repeat_support.py)
5de69552 preceded the calculation. The original point estimates were known.

**Neither test reaches its sample floor in any of 48 one-tag-per-date
selections.** This includes switches of wearer and assumes every alternate
view is usable under the same annotation checks. All six alternate views
contribute zero qualifying comparisons. The remaining shortage calls for
new observations or a different question.

## If another role starts in the gap, does the wearer slow its repeat less?

The original greedy rule attains the maximum of 16 matches across five
dates. Each match consumes four distinct wearer calls. For every allowable
pair of repeats, enumerate the two possibilities of accepting it and
removing conflicts, or skipping it. Keep the number of solutions and
smallest and largest sums of log changes by size. Separately solve a binary
linear program with capacity one per source call. Both agree on every
maximum and the primary extrema. All allowable individual comparisons
also agree with the original matcher applied to two repeats at a time.

| Primary tag | Allowable comparisons | Greedy | Maximum | Ways at maximum |
|---|---:|---:|---:|---:|
| sw106a | 0 | 0 | 0 | 1 |
| sw114b | 3 | 1 | 1 | 3 |
| sw119a | 0 | 0 | 0 | 1 |
| sw061b | 21 | 8 | 8 | 360 |
| sw078a | 3 | 1 | 1 | 3 |
| sw085a | 20 | 3 | 3 | 55 |
| sw090a | 11 | 3 | 3 | 40 |

The no-mark minus marked log duration changes averaged by date reproduce
**−0.010256**. All 7,128,000 maximum sets have the same per-date counts.
The attainable range is **−0.027555 to +0.011936**. This follows by
choosing each date's extreme sum, dividing by that date's count and averaging
over the five dates. Dates share no call IDs. Even choosing matches with
knowledge of the outcomes cannot attain the planned +0.02 at this size.
The sign can reverse. The 20-match floor still fails. This bounds the
statistic under these rules, with no confidence bound on an animal effect.

## At three seconds, does an unfilled interval predict a same-type return?

The second rule asks whether the wearer starts a matching coda by ten
seconds. Its support requires both prompt conditions within the same
recording, type, click count and prior-activity stratum. An explicit search
for an opposite-context partner recovered exactly the retained anchors.

| Primary tag | Unfilled | Prompt |
|---|---:|---:|
| sw061b | 7 | 11 |
| sw078a | 2 | 3 |
| sw085a | 3 | 3 |
| sw090a | 2 | 2 |

Other primary tags have zero. The original 11/14 versus 16/19 repeats
and equal-date, equal-stratum difference of −13.57 percentage points
reproduce. At four or more informative dates, the best joint support is
still 14 and 19 versus the required 20 per arm.

## Where the extra views go

Compared with the original 2,491 calls, the six other views add 539 rows
including 167 wearer marks. They supply 36 unfilled and three marked
same-type intervals for #1071 before matching, and eight eligible anchors
for #1074 before requiring both conditions. None finds a qualifying
opposite context. These inventory increments are differences of the two
printed selection flows. No alternate outcomes enter the reported bounds.

The seven dates have 2, 2, 2, 1, 3, 1 and 2 views in calendar order.
Each view retains the original cross-tag screen against all others.
Within-recording matching means changing the chosen daily view leaves
the other dates intact. Both calculations preserve the primary records
exactly and never count two views as independent evidence.

## Replay

Use Python 3.11+, NumPy and SciPy with scipy.optimize.milp. Tested with
NumPy 2.3.5 and SciPy 1.16.3. In a single source folder P put the unmodified
[slower_retries.py](https://github.com/alitsvin/whales2human/blob/1d3541178d2911f5b248b49f3b2bf1a24fc1999e/experiments/slower_retries.py),
[masked.py](https://github.com/alitsvin/whales2human/blob/1d3541178d2911f5b248b49f3b2bf1a24fc1999e/experiments/masked.py),
[inputs.sha256](https://github.com/alitsvin/whales2human/blob/1d3541178d2911f5b248b49f3b2bf1a24fc1999e/experiments/inputs.sha256)
and [silent_repeat.py](https://github.com/alitsvin/whales2human/blob/ac0419d07d326c8a675f5f2841599abbd3bf4bfd/experiments/silent_repeat.py).
The two heads share identical masked.py and inputs.sha256. Preserve original
bytes. The replay verifies these files and the parent loader checks both CSVs.

```sh
python -I -B experiments/repeat_support.py "$P" "$D"
```

D contains S01/sperm-whale-dialogues.csv and Assayag/roles.csv. Credit
the Dominica Sperm Whale Project, Sharma et al. and Assayag et al.
[Data provenance and terms](https://github.com/alitsvin/whales2human/blob/1d3541178d2911f5b248b49f3b2bf1a24fc1999e/SOURCES.md).
No source data included. Dates, recordings and roles are reused. A mark
does not establish a reply or hearing, and no mark cannot establish
silence. The first study conditions on a repeat. Only the second asks
whether a matching start occurs.
