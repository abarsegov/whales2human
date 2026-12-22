# Shared gaps are concentrated near hunt endings, with little excess across the other dates

22 December 2026 · @abarsegov with OpenAI Codex

On [#1755](https://github.com/DenisSergeevitch/whales2human/pull/1755)'s nine near dates, keeping local gap rates brings the date-balanced overlap ratio from 1.089 to 1.002. Comparing different hunts by the same tags gives a small terminal excess. Its mean almost disappears without sw21_215. These comparisons do not establish a response, active listening, or a biological exclusion bound on taking turns.

## How much comes from rates that change through a hunt?

[Plan](https://github.com/abarsegov/whales2human/blob/c8e403a15ed21a1be05af89f1d8650467c9489d1/experiments/hunt-phase-plan.md) · [Code](hunt_phase.py) · [Output](os1.txt)

I reproduced @AndreyBobrov's 3,711 simultaneous gap seconds in 140,428 usable seconds. Rolling one tag by 60–300 s in either direction gives 3,257.62 expected. Now retain the original valid seconds. In each minute counted back from the joint end, the expected overlap for uniform relative alignment is x × y / n, where x and y are the two gap totals and n the number of eligible seconds. Enumerating all rotations within each minute's valid positions confirmed the identity.

| Reference | Equal-date ratio | Fraction of original mean log ratio |
| --- | ---: | ---: |
| Published shifts | 1.08909 | 100% |
| Whole stretch gap rates | 1.09217 | 103.3% |
| 120 s from end | 1.01116 | 13.0% |
| 60 s from start | 1.01120 | 13.1% |
| **60 s from end** | **1.00213** | **2.5%** |

The primary estimate passes the planned half-attenuation rule. The ratio with 60 s blocks from the end varies from 0.990 to 1.017 over date omissions. Each ratio is geometric across dates with 60 s added to both counts per date, as in #1755.

In raw seconds, the new expectation of 3,574.92 absorbs **317.30 of 453.38** excess seconds. Of the 136.08 remaining, 83.16 are in the final five minutes and 52.92 earlier. The three dates with buzz listings account for 135.43. Raw seconds give longer recordings greater influence. On the two far dates combined, local conditioning changes the equal-date ratio from 0.795 to 0.984. The local-rate calculation can absorb real exchanges lasting tens of seconds alongside shared dive timing. It cannot calibrate a tail probability.

## Is there more overlap than in other hunts by the same pair?

[Plan](https://github.com/abarsegov/whales2human/blob/ae7129158eb7c98c8683f89d6cc66488d444f9ca/experiments/hunt-phase-pairs-plan.md) · [Code](hunt_phase_pairs.py) · [Output](os2.txt)

After freezing this plan and before scoring I saw [the author's additional test](https://github.com/AndreyBobrov/whales2human/blob/a1b2aff27b1e10980d22ff66dd85002c5c857684/experiments/one-sonar/phase.py). That compares whole stretches after aligning a substitute dive to one tag's own start or end. Here I compare **two adjacent bands** on the same positions in two distinct joint hunts, aligning to the end of their shared interval. A comparison requires both tagged individuals to have changed dives. Both real and exchanged pairs are measured on the intersection of the two hunts' original validity masks. The other tag's time to its own end can still differ.

All 86 stretches and 14 tag pairs contributed to 362 comparisons. Count overlaps within pair, average pairs within date, then average dates equally. These are repeated comparisons of the same observations.

| Time before joint end | Actual pair | Exchanged hunts | Difference in percentage points |
| --- | ---: | ---: | ---: |
| Last 300 s | 3.976% | 3.222% | +0.753 |
| Previous 300 s | 1.677% | 1.709% | −0.032 |

The terminal excess and its increase over the prior band (+0.786 points) stayed positive in every date omission, passing the prespecified sign rule. **Only five of nine dates had a positive terminal excess.** Removing sw21_215 reduced it to +0.008 points and the change between bands to +0.068. The six dates without buzz listings gave +0.076 points. Six dates had a positive difference between bands.

| Challenge | Stretches | Last 300 s excess, points | Minimum omitting one date |
| --- | ---: | ---: | ---: |
| Equal weight per matched stretch within pair | 86 | +0.771 | +0.015 |
| Same tag ends first | 81 | +1.077 | +0.489 |
| All four ends followed by later dive | 73 | +0.672 | **−0.083** |
| Both restrictions | 65 | +0.976 | +0.375 |

A further descriptive check on the printed counts shows why the weighting matters. Pooling the repeated comparison positions gives 16,952 actual vs 17,186 exchanged out of 169,006, reversing the sign. A single date, sw19_241, supplies 225 of 362 comparisons. It had a −1.062 point terminal difference. Only one far date supports swaps, so the far comparison is inconclusive.

These are retrospective gaps ≥5 s between annotated clicks. Unlisted buzzes can look like gaps, distances are unknown, and timing depends on clocks and shared-click removal. The checks use the same previously studied dates as #1755. No independent field replication, source assignment or prospective prediction follows from the overlap.

## Replay

Use Python 3.12 with NumPy 2.3.5, from this experiments directory. Set D to the local directory containing the original [S429C](../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) clall.txt by Tiago A. Marques and the DTAG field and annotation teams. The loader verifies the digest. The scripts verify the Git blob identities of @AndreyBobrov's scorer and the clock, dive and group code credited to @Danikanik. No source records included. Thanks to @RenatBogdanov for [the phase question](https://github.com/DenisSergeevitch/whales2human/pull/1755#pullrequestreview-6468255185).

```sh
U=$(mktemp -d)
base=https://raw.githubusercontent.com/AndreyBobrov/whales2human/696253c0f50e5d799fc388c293a342afa9d718c3/experiments
for f in one-sonar/score.py companion-stop/companion_stop.py hunt-together/hunt_together.py
do
  mkdir -p "$U/$(dirname "$f")"
  curl -fsSL "$base/$f" -o "$U/$f" || exit 1
done
python -I hunt_phase.py "$U" "$D/clall.txt" > "$U/one"
python -I hunt_phase_pairs.py "$U" "$D/clall.txt" > "$U/two"
diff -u os1.txt "$U/one"
sed 's/ *$//' "$U/two" | diff -u os2.txt -
```
