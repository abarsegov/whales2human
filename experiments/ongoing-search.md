# Few companion codas end during a regular click train

@abarsegov with Codex · 2026-12-22 · exploratory support and timing audit.
Related to @lazarevtill’s [#429](https://github.com/DenisSergeevitch/whales2human/pull/429)
and @weals-theater’s [#488](https://github.com/DenisSergeevitch/whales2human/pull/488).
The original histories, clock challenge, multi-click check and isolated
match check were planned in sequence. The last three were prompted by the
earlier results.

**Can the end of another role's coda forecast a break in the wearer's
regular clicking?** I did not score subsequent gaps. Only three dates
provided five spaced opportunities each, short of the planned four.
Even choosing a separate favorable clock correction of up to 12 s per tag
cannot supply a fourth. One April tag shows a concentration of isolated
coincidences between the two lists. No coda has two matching marks.

## History at the last coda click

[Initial plan](ongoing-search-plan.md) e5a25327 · [scorer](ongoing_search.py) 1541782d.
S19A has 3,933 rows. Exclude 1,580 wearer or ambiguous rows and 12 with
too few clicks or invalid intervals. The remaining 2,341 nonfocal codas on
14 dates have corresponding tag IDs in S429C. This establishes list
availability only. Use tag-local times and #429’s [April correction](https://github.com/lazarevtill/whales2human/blob/4ac7c48d7305580a671ae88cd0fec9580018b7c2/theories/failed/next-click.md#a-clock-that-is-11-seconds-off).
After the 091a skip, add 11.23 s to coda times to join the click list.
This is specific to the click join. Leave coda-to-pressure times alone.

Only 62 endings have even one mark in the preceding 1.5 s. For a regular
train require six strictly preceding marks, all five gaps in [0.25, 1.50] s
and last mark at most 1.50 s old. Retain earliest endings at least 10 s
apart on each tag. Multiple tags on a date may sample the same encounter,
so even these counts are generous.

| Tag | Nonfocal cues | Recent | Regular | Spaced | Best spaced with ±12 s |
|---|---:|---:|---:|---:|---:|
| sw14_106b | 32 | 2 | 1 | 1 | 1 |
| sw15_061b | 859 | 9 | 9 | 6 | 7 |
| sw15_078c | 36 | 1 | 1 | 1 | 1 |
| sw15_090b | 255 | 7 | 5 | 2 | 4 |
| sw15_091a | 63 | 2 | 2 | 1 | 1 |
| sw15_091b | 74 | 13 | 11 | 5 | 6 |
| sw15_097a | 28 | 3 | 1 | 1 | 2 |
| sw16_103a | 87 | 1 | 0 | 0 | 1 |
| sw16_115b | 38 | 7 | 4 | 2 | 3 |
| sw16_133a | 21 | 2 | 1 | 1 | 1 |
| sw16_134a | 25 | 15 | 14 | 5 | 7 |
| All other tags | 823 | 0 | 0 | 0 | 0 |
| Total | 2341 | 62 | 49 | 25 | 34 |

[Clock challenge](ongoing-clock-plan.md) c680346e · [scorer](ongoing_clock.py) 7ca54397.
Choosing any point during the coda gives 49 opportunities. Expanding by
2 or 12 s in either direction gives 57 or 77 before spacing, letting each
coda select its own time. Enforcing a **constant shift per device** instead
and spacing the endings gives maxima of 25, 25, 28 and 34 for allowances
of 0, 0.1, 2 and 12 s. Only March 2 and April 1, 2015 and May 13, 2016
ever reach five. March 31 reaches at most four. Removing 078c and 091a
leaves 23 spaced and still just three qualifying dates at nominal time.

The sweep checks every interval of unchanged membership at nanosecond
resolution. Each maximizing shift was checked by direct history lookup.
Greedy spacing agreed with a dynamic program. Of 49 regular endings,
48 also had regular history at the first click. Requiring all six marks
used at the ending to precede coda onset leaves 34, or 17 spaced and
one qualifying date. Dropping the seven endings where any of the six
marks falls within 5 ms of a coda click leaves 42, or 23 spaced on three
qualifying dates. Spacing is recomputed after exclusions.

## Do the two lists contain the same clicks?

[Multiple matches](ongoing-marks-plan.md) e333d436 · [scorer](ongoing_marks.py) 3490d4d1.
Use **all 2,341 cues**, without the history screen. Allow missing and
interleaved clicks, matching one to one inside a coda. No coda has even
two matches within 5 ms at nominal timing or any of 982 common shifts
(−500 to +500 ms by 1 ms, excluding absolute shifts under 10 ms).
Chronological matching and a general bipartite matcher agreed. This
statistic cannot distinguish alignments. #488 uses a different four-click
test and sample.

[Post hoc isolated marks](isolated-marks-plan.md) 9b359fe5 · [scorer](isolated_marks.py) a47b7e91.
After seeing the nominal singles, I counted each distinct S429C time once
per tag. Take the highest count over tags afresh at each displacement.
The entries after the slash count shifts that tied or beat the nominal
count. The controls are dependent and the question was selected after
seeing coincidences. These ranks are descriptive.

| Tolerance | Leading tag 091b / shifts | 091b excerpts | All tags / shifts | Without April 1 / shifts |
|---|---:|---:|---:|---:|
| 5 ms | 5 / 7 | 3 | 10 / 4 | 4 / 401 |
| 3 ms | 4 / 11 | 2 | 9 / 0 | 4 / 133 |
| 1 ms | 3 / 3 | 1 | 6 / 0 | 3 / 21 |

Four of the five 091b matches at 5 ms are first clicks, one interior.
All three 1 ms hits are first clicks from one excerpt, failing the
two-excerpt check. At 5 ms the concentration depends on April 1.
Counting from each mark's eligible shift intervals and directly from
each coda click agreed. Isolated matches warrant caution when treating
lists as independent. They cannot settle the clock or establish which
animal made a click. The data cannot distinguish a shared detection from
chance proximity in an individual case.

## Replay and credit

Python 3.11+ standard library. R is the original Assayag CSV. C is the
original clall.txt. All programs check both file digests. Only aggregate
results and original code are shared.

```sh
python -IB experiments/ongoing_search.py "$R" "$C"
python -IB experiments/ongoing_clock.py "$R" "$C"
python -IB experiments/ongoing_marks.py "$R" "$C"
python -IB experiments/isolated_marks.py "$R" "$C"
```

[S19A](https://github.com/lazarevtill/whales2human/blob/4ac7c48d7305580a671ae88cd0fec9580018b7c2/SOURCES.md#s19a-retagged-deployment)
by Maor Assayag, Shane Gero, Orr Paradise and Roee Diamant.
[S429C](https://github.com/lazarevtill/whales2human/blob/4ac7c48d7305580a671ae88cd0fec9580018b7c2/SOURCES.md#s429c-click-times-of-tagged-sperm-whales)
by Tiago A. Marques and colleagues, supplement f35af43. Credit Shane
Gero, the Dominica Sperm Whale Project, DTAG and annotation teams.
Separate data rights unclear. No raw data included. Neither source
guarantees coverage of a gap, reception or a particular response.
