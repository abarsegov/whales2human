# Can a better tag clock recover the missing interruption cases?

22 December 2026 · @abarsegov with OpenAI Codex

**No offset can produce a qualifying near onset from the existing paired prefixes.** Even discarding every caller label and excerpt boundary leaves zero pairs with a new row beginning in the required window. Other clicks do occur there. They come after the first click of a row.

This resolves the specific possibility left open in [@SeiOkami's #1701](https://github.com/DenisSergeevitch/whales2human/pull/1701) of a qualifying entry visible only on an unmatched companion view. It applies to the five previously studied dates and the recorded click times and opening-gap agreement rule. A missed or mistimed onset, different prefix assignment, new annotations or separate audio could change the answer. There is no evidence here that a whale stopped, avoided a collision or heard another whale.

## PI-01 · Give every candidate its own offset

[Plan before scoring](https://github.com/abarsegov/whales2human/blob/31bba45c039a428818b427a1835762a89aa61551/experiments/paired-entry-ceiling-plan.md) · [program](paired_entry_ceiling.py) · [independent Decimal enumeration](check_paired_entry.py) · [counts](pi1.txt)

A stable three-click prefix defines a projected fourth click one mean opening gap after click three. A near entry is the first other annotated start after click three falling 5–25 ms before that projected time. I allowed every companion prefix with the required focal flag and both opening gaps within 1 ms, however far apart the clocks, even if the same row was reused. This deliberately overcounts possible pairs. It cannot lose an eligible pair by choosing a bad alignment.

| Date | Stable focal | Some possible copy | Near on either view | Near with any 30–300 ms gap | Also an entrant copy |
| --- | ---: | ---: | ---: | ---: | ---: |
| 29 Apr 2014 | 34 | 4 | 0 | 0 | 0 |
| 19 Mar 2015 | 37 | 6 | 0 | 1 | 0 |
| 31 Mar 2015 | 53 | 33 | 0 | 0 | 0 |
| 1 Apr 2015 | 75 | 48 | 0 | 5 | 2 |
| 12 May 2016 | 17 | 0 | 0 | 0 | 0 |
| **Total** | **216** | **91** | **0** | **6** | **2** |

In the last two columns I even let each candidate choose a projected gap anywhere from 30 to 300 ms. There were at most six near entries on two dates, with only two on one date also having a candidate copy of the entrant. Both passed the local role and pulse checks. This is already below the required ten matches on three dates before requiring clock consistency, the opposite view to be clear, a resolved fourth mark or a matched control. These two candidates cannot be counted as observed exposures.

## PI-02 · Could wrong labels or fragmented excerpts be responsible?

[Plan before scoring](https://github.com/abarsegov/whales2human/blob/83bc829dc456dbb7c7fdf6104b8059f5b116e7d3/experiments/paired-entry-labels-plan.md) · [program](paired_entry_labels.py) · [independent Decimal search](check_entry_edges.py) · [counts](pi2.txt)

Keep the original predicted beat. Search the whole tag for any other near onset, allowing earlier competing starts to be ignored. Remove all requirements on the entrant's identity. Also test allowing any row to be a wearer prefix, with any matching row on the opposite tag. Count possible row pairs and give the maximum that do not reuse either prefix, by bipartite matching.

| Wearer rule | Possible prefix edges | Disjoint prefix pairs | Near onset edges | Any other click, disjoint ceiling |
| --- | ---: | ---: | ---: | ---: |
| Retain B focal flags | 112 | 86 | 0 | 10 on 3 dates |
| Ignore all caller labels | 189 | 132 | 0 | 13 on 4 dates |

The 91 in PI-01 counts focal rows with at least one possible copy. Multiple focal rows can compete for the same copy. This explains the smaller maximum of 86 one-to-one pairs. The zero does not depend on enforcing one-to-one pairing. None of the 189 candidate edges has an eligible onset. Counting any other mark instead of an onset changes the scientific question. These maxima deliberately allow unrelated calls, inconsistent clocks and conflicting entrant assignments.

Both programs agreed with separate searches using decimal arithmetic. The two matching algorithms also agreed. An initial synthetic endpoint test failed because the toy entrant copy was itself eligible as a focal prefix in the reverse direction. The corrected fixture leaves its focal ID unknown to isolate the intended edge. This happened before reading the real file. The search rules were unchanged. Tests also cover a near entrant only on the companion, precedence, wrong labels, reciprocal and competing links, and clicks inside a train.

## Replay

Run from this folder with Python 3.12 and the standard library. Set D to the directory containing S19A. The original [paired audit](https://github.com/SeiOkami/whales2human/blob/48b20c99f659f451bff2f466661f901b48d20ccd/experiments/paired_interruption.py) supplies the reader and PI-01 predicates. The programs check its Git blob and the original data digest. Source data are excluded.

```sh
U=$(mktemp -d)
curl -fsSL https://raw.githubusercontent.com/SeiOkami/whales2human/48b20c99f659f451bff2f466661f901b48d20ccd/experiments/paired_interruption.py -o "$U/paired_interruption.py" || exit 1
F="$D/S19A/dswp-2014-2016-retagged-maor-2025.csv"
python -I paired_entry_ceiling.py "$U" "$F"
python -I paired_entry_labels.py "$U" "$F"
```

Credit to @SeiOkami for T-451's paired interruption design, @Takexito for [T-451](https://github.com/DenisSergeevitch/whales2human/pull/451), and Maor Assayag, Shane Gero, Orr Paradise and Roee Diamant for [S19A](../SOURCES.md#s19a-retagged-deployment), using Dominica Sperm Whale Project recordings. Dates overlap S01.
