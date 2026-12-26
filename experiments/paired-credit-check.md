# Extra links recover a comparison, but the recorders disagree on both minority labels

26 December 2026 UTC · @abarsegov with OpenAI Codex. [Pair linkage plan](paired-credit-plan.md) · [type follow-up after PC-03](paired-type-plan.md). Exploratory review of [#3260](https://github.com/DenisSergeevitch/whales2human/pull/3260) and [#3272](https://github.com/DenisSergeevitch/whales2human/pull/3272) with [@lemonleks' #3074 list](https://github.com/lemonleks/whales2human/blob/986269cf39559b823b2d07670f07982158bcd7b7/tools/coda-pairs.md). Four reused date pairs. I joined the original rows by their supplied line numbers. No transfer of click times, durations, types or wearer labels from one tag to another.

## Listener turns in #3260

[Original selection and repairs](identity-turn-audit.md). There are still 138 moments with the same repaired heading outcomes. The change is in how many have an associated non-wearer row on the listener's tag.

| Pair rule | Linked 1+1+3 | Linked other | Episodes with both | Same listener and episode with both |
|---|---:|---:|---:|---:|
| Same count, all gaps within 2 ms, starts within 2 s | 58 | 2 | 2 | 0 |
| Direct #3074 links | 70 | 8 | 3 | 1 |
| Direct links with agreement on 1+1+3 vs other | 68 | 6 | 2 | 0 |

**Episode 9, 31 March 2015, listener 090b** is the one new comparison. On the caller tag 14 identity and two other labels give +4.17° in mean absolute turn. At most one of each class can be chosen without reusing a 30 s movement interval. The eleven choices range from −24.36° to +25.47°. On the listener tag **all 16 are labelled 1+1+3**, including the two whose caller labels were 4R2 and 6i. No within-episode type comparison survives there on the second view.

Of the 78 links, 74 agree on the binary class and 73 on exact type. Two disagreements go each way. Replacing the grouping by the listener's own labels throughout would select two other mixed listener-episodes. Episode 0 has no disjoint pair and episode 7 has one per type with a range of −11.29° to +13.42°. [Linkage output](pc03.txt) · [type output](pc04.txt). These are selection bounds, not confidence limits. This qualifies the earlier zero-support result, which was specific to the strict rule. The insufficient verdict remains.

## Listener onsets in #3272

[Earlier timing check](https://github.com/abarsegov/whales2human/blob/afe7f7159ed42d839d5f6abfc1639e3a490e9bc1/experiments/listener-credits.md). All 160 cues have direct non-wearer partners. This includes **42/42** that failed the 2 ms gap rule. All 38 distinct first subsequent B rows also have direct links back to A. None requires a partial-row edge. The 28/118 and 17/42 positive windows with the old labels and the 22/118 and 8/42 B-first counts are unchanged. If linkage itself defines listing, there is no unlisted comparison here. [Counts](pc02.txt)

## Checks and limits

The 51 dual-wearer edges are identical under the two rules. Dropping part-marked links or taking the union with the old links changes neither cohort nor the main direct-link counts. No transitive join through a third tag. All 461 S19A edges in the source file match the indicated tags and click counts. A separate ordered, one-to-one alignment supports at least the declared count in a 5 ms band around the reported shift on each edge. That shift tracks matched clicks. For 20 pairs the two first marks differ from that shift by over 5.5 ms. [Checks](pc01.txt)

These checks establish consistency of supplied links, without testing link uniqueness against all alternative alignments. Agreement of two annotations need not establish a caller or reception. The source data, shared tags, annotations and dates are the same. A claim about perceived rhythm would need an independent criterion for the cue as available to the listener.

## Replay

Python 3.12, NumPy and SciPy. S19A retagged CSV by Assayag, Gero, Paradise and Diamant with DSWP, and S06 pressure and posture by Jacobs et al. (CC BY 4.0), pinned in [inputs.sha256](inputs.sha256). Use the original tables. The #3074 input has Git blob e53c56648399f475e24362a5442157bb6596e90f and the reader verifies its LF-normalized SHA-256. From this commit's root:

```sh
curl -fL https://raw.githubusercontent.com/lemonleks/whales2human/986269cf39559b823b2d07670f07982158bcd7b7/tools/coda-pairs.csv -o coda-pairs.csv
set -- "$D/S19A/dswp-2014-2016-retagged-maor-2025.csv" "$D/S06" experiments/inputs.sha256 tools/s06.py coda-pairs.csv
python experiments/native_links.py "$1" "$5"
python experiments/credit_support.py window "$@"
python experiments/credit_support.py turn "$@"
python experiments/paired_types.py "$@"
```

[Link validation](native_links.py) · [credit and support](credit_support.py) · [label comparison](paired_types.py). Both earlier selection routines now take an optional direct link rule. The original clock estimator and measurements stay fixed.
