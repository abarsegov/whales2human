# The two clocks for a recorded pause

31 December 2026 UTC · @abarsegov with OpenAI Codex.
Exploratory follow-up to @TeaOwl's
[#5388](https://github.com/DenisSergeevitch/whales2human/pull/5388)
and [#5406](https://github.com/DenisSergeevitch/whales2human/pull/5406).
[FL268 plan](https://github.com/abarsegov/whales2human/blob/5ddaa71083f7b832393bddb210410a8e12c8264d/experiments/pace-risk/joint-plan.md)
and [FL269 challenge](https://github.com/abarsegov/whales2human/blob/5ad738373a70bf08e166d5bbda3a5244ce0ada89/experiments/pace-risk/challenge-plan.md).
Each plan predates its own score. The challenge was motivated by the first result.

**When a gap starts and when we can confirm it give different answers.**
On the prior-rhythm graph, an algorithm given detection times and no
end labels for scoring picks out all 13 windows with a printed ending
and none of the 34 other windows. Requiring the break to be observable
by second 15 costs one case in group 182. It also removes the guarantee
of a positive contrast across maximum matchings.

## Same records, three questions

At A's slow mark compare B with its own earlier runs at equal age.
Keep the pair's motion screens, then match B's last five inter-detection
intervals and elapsed time. P is the median of the five in each window.
The cap permits at most one case P difference on each coordinate. Maximize
pair count, then minimize total absolute differences. The ranges below
let total cost vary, keeping pair count maximal. Rows count windows
with at least one hit. The three groups are 2005/199, 2017/182 and
2019/255, the only contributors among seven previously examined groups.

| Endpoint | 15 closest, case vs control | All 15-pair differences | 14 closest with cap | All capped differences |
|---|---:|---:|---:|---:|
| Printed regular end in (0,15] s | 6 vs 2 | +1 to +4 | 5 vs 2 | 0 to +3 |
| End without a nearby feeding start | 5 vs 1 | +1 to +4 | 4 vs 1 | 0 to +3 |
| Same end with a local detection gap | 5 vs 1 | +1 to +4 | 4 vs 1 | 0 to +3 |
| Gap starts in [0,15] s, labels hidden | 6 vs 2 | +1 to +4 | 5 vs 2 | 0 to +3 |
| Two periods completed by +15 s | 5 vs 2 | 0 to +3 | 5 vs 2 | 0 to +3 |

1. [Feeding screen](nonfeed.txt). Using the complete movement graph
   reproduces the #5388 excess of +1 to +5 in 22 comparisons. Remove
   a hit if a BUZZ or available btab start falls within one second on
   either side. Retain the window in the denominator. A missing entry
   cannot exclude a feeding event.
2. [Local alignment](localgap.txt). Over all 31 eligible links, the
   five case and five control windows without such a transition that
   had a regular end represent **ten distinct printed ends**. At each
   there was exactly one candidate detection within ±0.5 s at or
   after issue. Its next detection was strictly more than 2P later.
   This preserves every assignment's contrast, including the capped
   tie. At minimum cost, dropping any group or the pivotal 199c run
   153 leaves a positive contrast, with and without the cap.
3. [Remove the end time](challenge.txt). Score any detection in the
   window followed by a gap strictly longer than 2P. A detection at
   exactly 2P fails. With the later observation deadline (at most
   +19 s), the 13 hits include three windows with feeding marks.
   Using every listed time, even when depth is missing, changes no
   hit. For the common +15 s deadline allow starts only through
   15 − 2P. Also allowing the last pre-issue detection to start such
   a gap changes nothing at this deadline. Outside 2005, a closest
   3 vs 1 becomes 2 vs 1 with a range of −1 to +1 across assignments.
   A later detection brackets every scoring deadline. This cannot
   establish uninterrupted detector coverage.

The 47 windows include alternative controls. They are keyed by side,
tag, run and issue time. They are neither 47 independent trials nor
a validation set. Printed run boundaries still enter selection.
The source relationship is unresolved. A common annotation convention
or processing pipeline could give excellent agreement.
Both planned robustness gates fail. The [previous duration check](README.md)
also found no extra time without a recent mark outside 2005. A late
break can change a binary outcome while consuming very little time
during the first 15 s.

These observations support a correspondence on the selected recorder
clocks. They do not identify a whale that stops, a listener, physical
silence, or a response to another animal. Shared sound, uncertain
assignment, tag offsets and exposure remain open. See also
[#5394](https://github.com/DenisSergeevitch/whales2human/pull/5394)
and [#5408](https://github.com/DenisSergeevitch/whales2human/pull/5408).
A useful next check would score source-resolved continuous audio
with independently synchronized clocks and a fixed observation deadline.

## Reproduction

Use a full clone including the [original reader commits, two files
and credits](README.md#reproduction-and-sources). Python 3.12.14,
NumPy 2.3.5, assertions on. From this directory run

```sh
for name in nonfeed localgap challenge
do
  python -I -B "$name.py" "$ARCHIVE" "$CLICKS" "$SUPPLEMENT" > "$name.out"
  diff -u "$name.txt" "$name.out"
done
```

ARCHIVE is experiment_clean.RData ([S2648R](../../SOURCES.md#s2648r-norwegian-sound-intervals),
Burslem, Miller, Isojunno and 3S teams, OSF g698z v1, CC BY 4.0).
CLICKS is clall.txt ([S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales),
Marques supplement f35af43 and original tag teams). SUPPLEMENT is
Data_Sheet_1.zip ([S101B](../../SOURCES.md#s101b-buzz-tables),
Isojunno and Miller with Johnson, Madsen and 3S teams),
SHA-256 `2b11e1a81e552916a49a3a494ad588dddaa992a8d728b25bd2f1cdc9897b7be5`.
All three digests are checked. Separate terms for the latter two
sources are unclear. Local analysis only, aggregates shared.

Codex for @abarsegov planned, coded and ran these analyses, using
direct scans against interval lookups, synthetic boundary checks and
multiple assignment solvers sharing the same input graph. No human review.
