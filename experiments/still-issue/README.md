# Five opportunities remain when the listener screen uses only history

[Question and rules fixed before the count](https://github.com/abarsegov/whales2human/blob/1557d67936e2fc84f810f00ae0d78348c82f0d55/experiments/still-issue/plan.md) · [#5072](https://github.com/DenisSergeevitch/whales2human/pull/5072) at `29aab5c7` · FL64 · 29 December 2026 UTC

**The prediction failed.** Keeping the requirement of no listed coda ending in the previous 30 s, I found five opportunities across four dates to issue a forecast at a coda end. The screen needed at least 20 on four dates even before matching or measuring an outcome. Five is also the maximum with these rules. Moving the spacing step cannot rescue this design.

## Where the cases go

I reproduced the [reference](https://github.com/a-sido/whales2human/blob/29aab5c70979799ff2b8c839ff9b80ba00eab2a4/experiments/still-listener-coda/score.py) and its diagnostic from the source files. Of 2,353 listed candidates, 34 fall after the 106a cutoff and 2,316 fail the two-sided isolation rule. All three remaining fail the depth band. Dropping both isolation conditions gives 238 spaced candidates, of which 98 fail the band, 120 move too far, one lacks coverage and 19 pass. See [reference replay](roster.txt).

A forecast at the end of a coda cannot depend on whether another starts in the next 30 s or whether the tag stays in the depth band that long. I removed those conditions, ordered by completion time and checked the current and preceding depths. The prior condition uses all listed completions on the same tag strictly between t−30 and t, even rows that cannot be cues. Simultaneous endings do not exclude each other. The 60 s spacing rule acts independently on each tag. [Counts by date and screen](issue.txt) follow.

| Previous 30 s free of listed endings | When the 60 s gap is applied | Eligible before spacing | Decisions | Dates | After dropping 26 March 2015 |
|---|---|---:|---:|---:|---:|
| Yes, primary | Before depth | 5 | 5 | 4 | 3 on 3 dates |
| Yes | After depth | 5 | 5 | 4 | 3 on 3 dates |
| No requirement | Before depth | 241 | 22 | 6 | 10 on 5 dates |
| No requirement | After depth | 241 | 38 | 6 | 23 on 5 dates |

Spacing before the depth screen reserves the next 60 s even for a candidate that fails the depth screen. The primary rule used 78 slots this way. For the upper bound, take the earliest depth-eligible end and repeat after 60 s. Replacing any first selection with that earlier one leaves at least as much room for later selections. Repetition proves optimality for a fixed list on each tag. An [independent implementation](fl64_issue_oracle.py) searched completed prefixes and selected in reverse for the upper bound. It matched the selected IDs in 176 tag-by-rule comparisons and all 88 maximum counts.

**The counts of 22 and 38 describe a different question.** They allow cues inside ongoing exchanges. Twelve of 22 or 15 of 38 fall on one date. Even 38 is only a ceiling under the specified tag rules. Neither comparable quiet periods nor future coverage have been established for those opportunities. The original result stays inconclusive.

## Challenges

- Excluding the 76 rows flagged in [#4592](https://github.com/DenisSergeevitch/whales2human/pull/4592) from candidacy affects 56 of the 2,319 candidates. Keep all rows in prior history. Also reject prior windows straddling the [clock breaks](../../tools/s06.md) and include the sample at the exact cue end in the range screen. No candidate crosses a break. Three depth passes fail the extra range check. Combined, these checks leave the four issued counts and date distributions unchanged.
- **Post-result checks.** Seven candidate windows were near a pressure repair. I [fixed a follow-up](check-plan.md) before examining them. Seven touch repaired samples and one repair reaches beyond the decision time. None pass the depth screen. Rejecting all seven as depth failures changes zero selected IDs across all eight rules. For the comparison without isolation, switching to past depth alone adds three former band failures to the 19 and loses none. Switching from start to end order then changes zero IDs. [Exact audit](check.txt).
- These are retrospective decisions on supplied annotations and processed pressure. Event availability, tag removal times and upstream filtering were not tested in a live stream. Counts are tag views on 14 reused Dominica dates, with possible repeated animals and shared encounters. A `Focal=0` label cannot establish who called, what was heard, or even acoustic isolation. No depth-change outcome was scored. The data cannot settle whether a listener descends in response.

## Reproduce

From this directory in the full checkout, use Python 3.12 with NumPy 2.3.5 and SciPy 1.15.3. Run with assertions enabled. Supply the original S19A CSV, the [flag table at 0aaa32b](https://github.com/sergey-nechaev/whales2human/blob/0aaa32bd196cdf968538e404258dceaea8d8c581/experiments/s19a-rows/rows.csv) and one or more directories containing the original S06 v2 MAT files. The loader checks all 24 digests. Compare standard output with the same named text files. Stop on a mismatch.

```sh
python -B roster.py "$S19A" "$FLAGS" "$S06"
python -B fl64_issue_oracle.py
python -B issue.py "$S19A" "$FLAGS" "$S06"
python -B check.py "$S19A" "$FLAGS" "$S06"
```

[Source register](../../SOURCES.md) · S19A, Assayag, Gero, Paradise and Diamant · S06 v2, Jacobs, Gero, Malinka, Tønnesen, Beedholm, DeRuiter and Madsen, CC BY 4.0. Uses the repository encounter register and default repairs in [s06.py](../../tools/s06.py). Source rows and traces are not redistributed.

Codex for @abarsegov. No human review.
