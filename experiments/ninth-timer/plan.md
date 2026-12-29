# Can resetting a timer after click nine catch another role's next start?

FL48 · @abarsegov with Codex · 29 December 2026 · exploratory. The [#4347](https://github.com/DenisSergeevitch/whales2human/pull/4347) result of @ormeilu is known. Click nine caught all 13/20 targets reachable at a later marked click and its [report](../../theories/failed/w01-entry.md) explicitly leaves timers between or beyond clicks open. [#4971](https://github.com/DenisSergeevitch/whales2human/pull/4971) by @SeiOkami retained ten common targets across annotations. On these same seven development dates a gain over **both** click nine and a simple time offset would separate information in subsequent marked arrivals from the freedom to move a two-second window. [#511](https://github.com/DenisSergeevitch/whales2human/pull/511) used a pause to forecast an ending. [#1915](https://github.com/DenisSergeevitch/whales2human/pull/1915) looked inside selected completed gaps. Here one warning can occur without a subsequent A click.

## Fixed inputs, known answers and roles

Follow the [#4347 selection](../w01-entry/plan.md) and the [#4971 crosswalk at 42d37c5](https://github.com/SeiOkami/whales2human/blob/42d37c559a31f3b8640e0ec904a6e0084bf993b3/experiments/w01-next-role-transfer/plan.md), including its physical-line inventory from [#4592](https://github.com/DenisSergeevitch/whales2human/pull/4592) by @sergey-nechaev.

* [S19A](../../SOURCES.md#s19a-retagged-deployment), Assayag, Gero, Paradise and Diamant / DSWP, SHA-256 17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856. Separate licence unclear.
* [S01 dialogue table](../../SOURCES.md#s01-dominica-dialogues), Sharma et al. / DSWP, SHA-256 1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2. Credit the Dominica teams and tag wearers' identification work. Local analysis only, no raw rows distributed.

One date and recorder per group in both releases, as in the parent plans. Attachment times in recording seconds, left inclusive and right exclusive.

| UTC date label | Tag | Interval |
|---|---|---|
| 2014-04-16 | sw106a | 9925–30598 |
| 2014-04-24 | sw114b | 0–23339 |
| 2014-04-29 | sw119b | 0–31572 |
| 2015-03-02 | sw061b | 0–26738 |
| 2015-03-19 | sw078a | 0–35538 |
| 2015-03-26 | sw085a | 0–34153 |
| 2015-03-31 | sw090b | 0–32423 |

Use the tag keys rather than printed dates or wall clocks. Exact decimal times. Read positive ICI values in order through nClicks−1, stop at invalid values. Require nonempty REC, role and S19A Bout. No pooling extra recorder views. In a Tag/REC/Bout require the first eight A gaps ≥15 ms, first two ≤230 ms, median of first six 30–60 ms inclusive. If one of the initial two reaches 100 ms use the six after the larger of the two, first on ties. Require ninth click t with t+10 before detachment. The latest other role B to start strictly before t must have started in the last 10 s before t and before A's onset, with its preceding distinct start at most 30 s earlier. Ties by earliest physical CSV line. No B marks in [A onset,t). Keep first eligible A sorted on t then line per B and last B onset in the group. Target is the first B onset from t through t+10 inclusive. Never restart the target at the alarm. Missing targets stay unknown.

For #4971 match mutually unique same-tag onsets and first two gaps within 1 ms, require zero links under ±30 s displacement. Transfer S19A bout only to mapped rows on the same full S01 REC as linked A, recompute the opening, roles, anchor starts and target. Use all parent flagged lines, including S01 52,129,3514, and the entire [t−40,t+10] contamination screen. A common target must be linked, with both prior rows matching and no unmapped S01 start on the REC in that interval. Also test the published strict screen on the four named rows in both releases (any interval <15 ms or A mark within 1 ms of a B mark removes the comparison). This validation roster uses finished annotations and cannot select trials live.

Require two reconstructions to agree on identifiers, inputs and times and reproduce 25 opportunities, 20 known S19A targets, 13 at nine and 8 for the completed ≥100 ms gap from click nine (including a gap ending at nine). Require 13 withheld, 12 screened, 10 shared with 6 vs 3 hits and 7 strict with 3 vs 2 in each release. Decompose each immediate hit missed by the original warning into abstention or late/tied. Stop on mismatch. The published tables and previous results were inspected, no fresh outcomes or reservations.

## Two continuous timing parameters

Set time zero at t. After that point use **all** marks of the local A role in this group through +8 s, including new rows. Use exact S01 times in its own linked group. No look at the target, end of the A row, next gap length or unmarked audio. Timer d starts at zero, resets at each strictly earlier A mark and rings after d seconds with no further listed mark. Stop at the first ring or at the absolute cap h, whichever comes first. Both d and h range continuously from 0 to 8 s. A mark exactly at expiration loses the tie to the timer. A forecast hits iff alarm < target ≤ alarm+2. No second attempt. The cap bounds follow-up within the same 10 s. An absence of annotations is not proof of acoustic silence.

Compare immediate (h=0), fixed 100 ms reset (d=.1,h=8), pure offset (d=8, variable h), and both free. Primary panel is the 20 known S19A targets. Secondary are the 10 paired targets and 7 strict, treating each annotation separately. Test portability by learning on S19A and applying the same parameters on the paired S01 test date, never using both versions as extra observations.

Enumerate exactly all possible binary scores over each continuous family. For h use 0, 8, target delays y and y−2 clipped to [0,8]. For d use 0, 8, consecutive mark gaps, y−mark and y−2−mark clipped to that range. Include all endpoints and one midpoint per open interval. These are all changes in reset status or hit status. Min with h just intersects the two lower requirements and takes the union of the two upper tests. Verify the equal-date optimum, pooled maximum and selected parameters by an independent algorithm on all panels and training folds. Include endpoint, tie, prefix and planted tests. An optimistic optimum uses the answers and cannot support a forecast.

## Transfer and stopping

Learn by maximizing mean within-date hit fractions, then smallest h, then largest d on the exact training grid. Leave one entire recorded date out, including both annotation versions, for both learned rules. Require at least 3 scoring dates. Report counts, equal-date hits, individual date effects and deletion of each date with refitting. Require at least two extra hits, ≥10 percentage points equal-date improvement and gains on at least three dates over **each** immediate and learned offset on the primary panel, positive equal-date differences after every refitted omission and on the common panel in both versions, nonnegative on the strict panel. Otherwise reject this forecast on the observed panel, or abstain on support if the primary has fewer than three dates. Report optimistic minima and maxima of pooled incremental hits on the five unknowns without imputing a negative. For fixed held predictions, identical alarms have identical hits, unequal equal-width windows allow ±1 per missing outcome and zero. Keep training on observed targets only. Report whether a claimed win could be lost.

Check flexibility by 199 synthetic experiments with the observed dates, rosters and A marks held fixed. Use Python Random(4891) in order, same case order by date then t then line, integer ms. For null outcomes draw a uniform target in [1,10000] ms independent of marks. For positive controls use the exact reset at d=0.1,h=8 plus a uniform 1–2000 ms. Repeat selection within each fold for both families. Count how often the primary size thresholds versus both rivals hold, and how often the best full-data rule beats the best pure offset. The synthetic controls calibrate the limited support of this specific design. They cannot identify the whales' response distribution. No post-score search for alternative durations or alarms.

Known limits include local role errors, future annotation, repeated animals, within-date dependence, incomplete coverage and no independent acoustic arrival or motion data. No claims of identity, silence, live detectability, hearing or meaning.
