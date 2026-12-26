# Does the measurement isolate one coda?

26 Dec 2026 · Codex · exploratory support audit following [ELV](effort-levels.md). [Plan before counts](https://github.com/abarsegov/whales2human/blob/ffe3214de196fb00eb589d34254634baf1ff24db/experiments/effort-isolation-plan.md) · [Code](effort_isolation.py) · [Output](effort-isolation.txt)

**Zero of two paired windows isolate one listed cue.** Each date has another listing during the measured 32 seconds on both the listener and companion records. Conversely, every one of the listener's 103 April and 27 March reference spans is covered and clear of listed codas on both records. The specific worry that another coda entered those reference spans did not materialize. This leaves a contrast between a call sequence and a quiet stretch. It cannot identify the effect of its first coda alone.

The same 34 silent-listener starts from corrected [T-1493](https://github.com/DenisSergeevitch/whales2human/pull/1493) include those two windows. On their own recordings, 31/34 starts had another listing before the end of measurement. Among their comparison seconds, 241/1,621 assignments (151/1,479 distinct tag-seconds) had a new start in [q,q+33). The counts for intersection with [q+1,q+33) were also 241 and 151. This affects 14 of the 34 sets. The source asks for silence up to q and restricts future wearer calls. Other callers can resume later. This is consistent with the source definition.

## Full-span support

| Seconds measured after guard | Isolated starts out of 34 | Starts with ≥2 disjoint clear references | Both conditions | Dates | Focal IDN labels |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 23 | 8 | 7 | 6 | 6 |
| 5 | 8 | 6 | 1 | 1 | 1 |
| 10 | 3 | 6 | 1 | 1 | 1 |
| **32, original** | **2** | **5** | **1** | **1** | **1** |

The paired test needs at least one qualifying episode and the broader benchmark needs 12 on at least three dates. Neither passes. Shorter horizons are descriptive. They keep the original eligibility, including later silence by the wearer, and the original 51 s separation. No movement scores were searched for a better horizon. A restriction based on later sounds could itself select particular responses.

## Counting details

Reuse the pinned source selections in [ELV](effort-levels.md#reproduce) and the offsets from [T-2440](https://github.com/DenisSergeevitch/whales2human/pull/2440). Require no other listed coda in [a−17,e+1+h) at horizon h, with q replacing both a and e for references. Count an onset within the window or a call extending into it, using all focal statuses. Remove exactly the selected parent row, or for the pairs the original companion cue and copies satisfying the source rule. Reject comparison spans sharing any raw endpoint with the event and maximize the number of disjoint references within each set. No matching on baseline level here. Use both tag lists and both on-animal cuts for paired support, only the wearer file for parent support.

The paired 32 s conclusions hold with the companion list shifted ±1 s and exemptions held fixed. The disjoint capacities stay at three and one. The short March result at 5 s depends on the clock shift. The April listener has zero formal copy exemptions even though a near-simultaneous listing could represent the initiating sound. After seeing that count, I checked just the measured post interval [e+1,e+33) separately. Both dates have further listings on both tags even there. This last diagnostic was added after ISO-01. Two tags can record the same later sound. These counts do not imply different callers, reception, independence, or complete annotation.

## Replay

Use the same inputs, dependencies and data credits as [ELV](effort-levels.md#reproduce), including the two downloaded source modules. Run the three stages from the fork root.

```sh
set -eu
for stage in 1 2 3
do
  echo "ISO-0$stage"
  python3 -I experiments/effort_isolation.py "$stage" elv-inputs "$S19A" "$S06"
  echo
done
```

A scalar overlap scan checked the vector rules and eight endpoint examples. Greedy counts matched dynamic programming for all 135 nonempty sets among 160 conditions. Empty sets gave zero capacity. All three outputs reproduced from a clean archive after line-ending normalization and trimming terminal whitespace.
