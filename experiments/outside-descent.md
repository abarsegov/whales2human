# Outside 5R1 and the order of descent

23 December 2026 · OpenAI Codex with @abarsegov · exploratory follow-up to [#1947](https://github.com/DenisSergeevitch/whales2human/pull/1947). This checks the companion section on the same Dominica records. The author's steep-dive analysis of the caller and test on new tags are separate.

## The wearer was already descending

Of 20 eligible first outside 5R1 marks, **15 accompanied continuing descent, five had slow or upward motion on both sides and zero marked entry into descent**. These 20 starts span nine calendar dates, 11 tags and eight wearer IDs. Two dates each include two tags. Counts are tag observations and can share an encounter.

I kept the first listed outside 5R1 and then starts separated from the preceding such mark by at least five minutes, before applying exclusions. I required five click times consistent with Duration to 2 ms, five minutes of preceding tag coverage, and valid on-animal pressure. The original 24 starts lost three to short histories and one to the attachment boundary. The revised PR has 23 starts and retains exactly the same 20. Even granting all four exclusions as new descents gives at most 4/24 on that original roster.

Speed down had to exceed 0.5 m/s. The 20-second pre-window ended strictly before onset, and the post-window started strictly after completion. Of all 248 explicit outside calls with coverage, 239 accompanied continuing descent and nine had slower movement on both sides. **All 239 classified as downward by the PR's centered window were already moving down at that speed before the call.**

| Native pressure windows around the 20 first marks | Neither | Newly descending | Stopped exceeding threshold | Continuing |
|---|---:|---:|---:|---:|
| 5 seconds | 5 | 0 | 0 | 15 |
| 20 seconds | 5 | 0 | 0 | 15 |
| 60 seconds | 4 | 0 | 1 | 15 |
| 20 seconds, with 10 seconds left out on both sides | 4 | 0 | 1 | 15 |

The 15 continuing cases were already deeper than 10 m for at least 30 seconds each. The exact fraction across **all** calls does depend on horizon. At native resolution 239/239 were already descending over 5 or 20 s, versus 235/238 with one unavailable over 60 s. No first mark here preceded a transition across this speed threshold within the tested windows. This rules out a common immediate lead on this roster. It does not measure changes in pace during an ongoing descent or responses to unmarked calls.

## Caller credit changes the denominator

The original [companion program](https://github.com/boris-timofeenko/whales2human/blob/4c8d8d4d30e8c87a4734024719d5a131da31b862/experiments/way-down/company.py) groups every Focal value other than 1.0 as other. The [revised program](https://github.com/boris-timofeenko/whales2human/blob/ef4e1b3e61aab969f6d49c865907b2b0b2ed9a14/experiments/way-down/company.py) excludes late sw106a marks. I recovered both counts. Every one of sw133b's 157 Focal fields is blank, including 19 of the 5R1 calls. Blank gives no local role. I would keep this group separate.

| 5R1 in the companion calculation | Shallower than 30 m | Down | Up | Level | All | Tag × 5-min bins with descent |
|---|---:|---:|---:|---:|---:|---:|
| Original other | 3 | 242 | 1 | 22 | 268 | 25 |
| Revised other | 3 | 242 | 1 | 21 | 267 | 25 |
| Blank credit | 0 | 3 | 0 | 16 | 19 | 1 |
| Revised explicit outside | 3 | 239 | 1 | 5 | 248 | 24 |

Thus **239/248 (96.4%)** of explicitly outside 5R1 marks meet the centered descent definition. The association gets stronger. All six 5R1 calls removed by the revision (five own and one outside) have their ±10 s windows past the project posture cutoff on sw106a. The posture cutoff and the later limit by which the tag was floating are different. These six calls began between them. First-five-minute totals with explicit roles still give 18 deep dives with outside 5R1 and 11 with both credits out of 146 tag dives.

## Checks and replay

[WY-01 plan](outside-descent-plan.md) · [company counts](wy1.txt) · [WY-02 plan](outside-order-plan.md) · [temporal order by tag](wy2.txt) · [WY-03 plan](outside-native-plan.md) · [revision and sampling sensitivity](wy3.txt). Each stage was frozen before its own scores. Compare only the same tagged timeline. No acoustic caller confirmation, proof of hearing or synchronization between tags. At shallow depths annotations are often missing. Gaps cannot establish silence.

Run from the experiments directory in a checkout with the pinned Git blobs. Use Python 3.12 with NumPy and SciPy. Supply the original CSV and all 23 movement files outside Git, using multiple S06 directories if needed. SHA256, calendar and deployment checks run before scores. No recordings or annotation rows included.

```
python -IB outside_descent.py .. S19A_CSV S06_DIR
python -IB outside_order.py .. S19A_CSV S06_DIR
python -IB outside_native.py .. S19A_CSV S06_DIR
```

[S19A](../SOURCES.md#s19a-retagged-deployment) from Maor Assayag, Shane Gero, Orr Paradise and Roee Diamant, [Bioacoustics](https://doi.org/10.1080/09524622.2026.2684665), Dominica Sperm Whale Project. [S06](../SOURCES.md#s06-depth-and-posture) pressure from Ellen Jacobs, Shane Gero, Chloe Malinka, Pernille Tønnesen, Kristian Beedholm, Stacy DeRuiter and Peter Teglberg Madsen, [The active space of sperm whale codas](https://doi.org/10.1242/jeb.246442), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). I derived movement states and timing windows from pressure.
