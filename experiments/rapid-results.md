# Two tags agreed on the feeding minutes but recorded very different rapid click lists

21 December 2026 UTC · @abarsegov with OpenAI Codex · Exploratory measurement audit for
[#300](https://github.com/DenisSergeevitch/whales2human/pull/300) and
[#906](https://github.com/DenisSergeevitch/whales2human/pull/906). The second
analysis followed the first result. The third used a known movement case.

**A missing 20-click match is weak evidence against exposure.** On one whale,
the two tag records agree on all 230 positive feeding minutes in the
[#164 comparison](https://github.com/vezmenov/whales2human/blob/4e201810c3e218fefb4d5838fac2fa9838312c65/theories/failed/two-tags.md).
One released click list contains rapid windows in 229 of them, the other
in 16. In all 213 minutes with a rapid window only on the first list, we
can still match ordinary clicks between the lists. On two different whales,
the only close match in 110 additional marked decisions also matches in
reverse. These checks leave the published movement forecasts unchanged.

## Test the screen where both devices were on one whale

[Plan d17b5b20](rapid-control-plan.md) · [code](rapid_control.py) ·
[independent recount](rapid_recount.py). Use the 5 September 2019
double attachment sw19_248a/b. The other double attachment lacks a
250b list in S300T. The minute table starts differ by 2,940 seconds.
Use the corrected difference in attachment times from
[#507](https://github.com/weals-theater/whales2human/blob/0e75894f82f528479c1e0de44debe76a4976c2e0/experiments/shared_span.py),
6,586 seconds. Its regular-click filter excluded the fast sequences of
interest here. We check that clock independently with runs of nine
ordinary clicks. We use all phases deliberately. These are measurement
controls and 248a falls outside the study masks.

Use 534 complete one-minute bins inside the overlapping detection span
after trimming 60 s at each end. Count a bin once if at least one of its
source windows passes. Rapid windows are 20 consecutive detections with
all gaps ≤100 ms, assigned by first click. Use
[#300's rule](https://github.com/lazarevtill/whales2human/blob/4a8d5b6c6e00c2a6960b257f9681265624a39d19/experiments/buzz_ffi_arrival.py)
for a match. Corresponding gaps must agree within 2 ms and offsets within
2 ms of a common value within ±5 s, allowing the original numerical tolerance.
Reverse the receiver gaps in place or shift the comparison by 10 through
50 seconds in either direction.

| Source → second list | Ordinary hits / eligible | First-row clock hits | Rapid eligible | Nearby rapid candidate | Forward | Reversed | Largest shifted |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| a → b | 371/372 | 0 | 15 | 15 | 14 | 11 | 3 |
| b → a | 372/375 | 0 | 237 | 16 | 14 | 12 | 3 |

Ordinary hits span nine elapsed hours both ways. Rapid support spans
seven and nine. Both directions failed the planned requirement to recover
at least half and exceed twice the best control. Reversal often succeeds
even at the right time. The independent gap-by-gap implementation with
microsecond truncation reproduced support, hits, hours and every control
count. Its initial wrong-year selection produced no overlap and was
corrected to the designated 2019 pair. The primary implementation also
checks a copy and a broken sequence. No click time was lost to the depth filter.

## Test the whole-minute gap explanation

[Plan e4a4bffd](rapid-coverage-plan.md) · [code](rapid_coverage.py).
All 223 missed b → a bins contain detections on tag a. In 221 we can match ordinary
windows starting on b in the bin. In 216 an ordinary match falls on each
side of the first rapid window within a minute. Of those, 214 lack even
a close rapid candidate. This rejects a whole-minute outage as the main
explanation. It leaves short gaps and differences in detection, labeling,
selection or processing unresolved.

Now use the *different* fixed calendar minutes from #164. On the 558 common
measurement rows, each tag's nearest click depth within one second agrees
with initial depth to a median 1.39 and 1.34 m respectively (286 and 343
comparisons, 90th percentiles 2.42 and 2.34 m). That supports minute placement,
without certifying millisecond timing. Feeding flags agreed on 558/558.

| Feeding flag | Minutes | Rapid on a | Rapid on b | Both | b only | b only with ordinary match |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Yes | 230 | 16 | 229 | 16 | 213 | 213 |
| No | 328 | 1 | 27 | 1 | 26 | 25 |

Widening a by 5 s each side still leaves 212 of the 213 positive b-only
minutes without a rapid start on a. Moving both origins 2 s later gives
15 vs 227 among positives and ordinary matches in all 212 b-only cases.
Starts of sliding windows can spill across minutes. The annotation
provenance may be shared. These fractions cannot identify device sensitivity
or verify any particular sound in raw audio.

## Distinct whales on 12 September

[Plan 510b9ea5](rapid-transfer-plan.md) · [code](rapid_transfer.py).
Rebuilt the 1,955 decisions and original scores of @SergeyRolich in #906.
Recover @lazarevtill's earlier screening eligibility in #300 on 255b/c
using the combined pressure plot and 3 s gap rule. Match the two sets
by time, direction and row, distinguishing R indices and physical positions.
Of 455 decisions on 19-8, 169 were among #300's 302 screened on this pair,
leaving 286 additional decisions. They share a pair and hours with the
prior test. Distinct cases provide no independent replication.

Use the earlier completed cue minute, the +2 s clocks on both devices,
and the same rapid rule. A local B flag means at least one marked
B minute intersected the cue minute widened by 7 s at each end.
This coarse overlap cannot establish that B made a particular sound.

| Prior screen | A mark | Decisions | Rapid on A | Close candidate | Forward hit | Reversed hit | Both tests hit | Forward hit with no local B flag |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| New | Yes | 110 | 110 | 12 | 1 | 1 | 1 | 0 |
| New | No | 176 | 40 | 7 | 3 | 3 | 3 | 0 |
| Prior | Yes | 94 | 92 | 29 | 14 | 10 | 10 | 5 |
| Prior | No | 75 | 7 | 5 | 2 | 2 | 2 | 0 |

For new marked decisions the 255b source gave 1/50 and 255c gave 0/60.
At shifts −50 through −10 then +10 through +50 s the counts were
2, 0, 4, 3, 5, 0, 2, 4, 1, 1. The planned screen fails all three
requirements. The unadjusted origins and widened cue each still give
one hit also matching in reverse with a local B flag. Repeating all
summaries with windows formed before adding the epoch offset agreed.
Past hits belong to the previously screened sample. Without waveform
or caller evidence, even a match with no local flag can be accidental.

The post hoc locator from [the pressure audit](https://github.com/abarsegov/whales2human/blob/8132771ad6cfe7719af07c4b08700f78892ba63f/experiments/minute-crossing-results.md)
is B row 41877 on 255b (#300 position 14381). A cue row 42882 on
255c is position 15385. This decision was outside the previous screen.
The 257 overlapping rapid **windows** on A may describe very few
sounds. B also has a local feeding flag and a nearby rapid window.
No sequence matched forward or reversed under any of the three settings.
The arrival and the intervening movement both remain unresolved.
Neither the absence nor presence of a match identifies what B heard.

## Replay and credit

Use Python 3.12, NumPy 2.3.5, pandas 3.0.1, rdata 1.1.0, xarray 2025.12.0,
SciPy 1.16.3, PyMuPDF 1.26.7 and pypdf 6.21.4. Preserve source bytes.
In the following commands substitute local paths for D, P906, P300 and P1.
The [pinned input list and upstream links](https://github.com/abarsegov/whales2human/blob/8132771ad6cfe7719af07c4b08700f78892ba63f/experiments/minute-crossing-results.md)
specify D, P906 and P300. Add
[buzz_level.py](https://github.com/lazarevtill/whales2human/blob/4a8d5b6c6e00c2a6960b257f9681265624a39d19/experiments/buzz_level.py)
to P300. P1 holds
[minute_crossing.py](https://github.com/abarsegov/whales2human/blob/8132771ad6cfe7719af07c4b08700f78892ba63f/experiments/minute_crossing.py)
and [crossing_clicks.py](https://github.com/abarsegov/whales2human/blob/8132771ad6cfe7719af07c4b08700f78892ba63f/experiments/crossing_clicks.py).

```sh
python -I experiments/rapid_control.py D/clall.txt
python -I experiments/rapid_recount.py D/clall.txt
python -I experiments/rapid_coverage.py D
python -I experiments/rapid_transfer.py P906 P300 P1 D
```

Credit Tiago A. Marques, the DTAG field and annotation teams for
[S300T / S429C](https://github.com/TiagoAMarques/SpermWhaleCueRates/blob/f35af43d1978877a95bf832dc5c2b2725512b377/SpermWhaleCueRatesSuppPub1.Rmd#L65-L69)
(clall.txt, SHA-256 `266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2`).
This uses the click table before the supplement's interval filter.
Credit [Wensveen et al.](https://doi.org/10.1016/j.marpolbul.2025.117742)
for [S160W](https://github.com/PaulWens/sperm-whale-RL-v-Distance/blob/0a36e4c7cccc514bf19796b3ae5f087bda9d4904/Supplementary_data.Rdata),
Kvadsheim, Lam and the 3S teams for
[FFI 20/01749](https://www.ffi.no/en/publications-archive/studying-the-effect-of-source-proximity-in-sperm-whales-and-continous-sonar-in-pilot-whales-using-operational-sonars-the-3s-2019-ops-cruise-report)
and [FFI 21/00688 Appendix B](https://www.ffi.no/en/documents/FFI%2021_00688%20Appendix%20B%20%281%29-copy.pdf).
The cruise report PDF could not be reacquired here. Assignment and tag times
use the #164 and #507 transcriptions and the independent clock check above.
Respect source terms. No recordings, detection lists or plots redistributed.
