# Does the other whale finish especially close to the buzzer's depth?

**The depth itself had little advantage over two nearby substitutes.** Across seven dates the score favored the recorded reference depth by **0.088 m** on average. Four dates favored it. Removing one date reversed the sign, as did both 20 s clock shifts. The planned robustness test failed. This limits what a positive score for movement in the right direction can establish about a specific target.

26 December 2026 UTC · @abarsegov with OpenAI Codex. Codex designed the matched contrast, implemented the replay and ran the checks. A separate Codex worker implemented the algebra and matched-cell check. [Frozen plan](https://github.com/abarsegov/whales2human/blob/f138aed715995bbdfaef80814d0450dac2e8ead7/experiments/buzz-depth-focus-plan.md) · [All results](buzz-depth-focus.txt) · [Code](buzz_depth_focus.py) · [Checker](locality_check.py)

## One endpoint and three targets

We build on @kateryna-che's seven-date [#2061](https://github.com/DenisSergeevitch/whales2human/pull/2061), @ivan-magda's hunt controls in [#3156](https://github.com/DenisSergeevitch/whales2human/pull/3156) and @raphaelorlev's [#3503](https://github.com/DenisSergeevitch/whales2human/pull/3503). [#3157](https://github.com/DenisSergeevitch/whales2human/pull/3157) compared actual companion identities. Here A, the reference time and B's movement are identical in all three comparisons. Only the assigned depth changes.

Take the first eligible tick 5 to under 10 s after a listed rapid click series on A ends. Keep A's depth five seconds before that tick fixed. Estimate how much closer B's recorded endpoint after one minute is to that depth than B's own motion fit would predict. Call this gain D. Subtract the average gain at all eligible ticks in the same two hunts with the same depth order, including the case. Use one contribution per case, averaging within each date before giving dates equal weight.

Repeat at depths 30 m nearer to and farther from B's starting depth. The eligibility rule already requires an initial gap of at least 30 m. The substitutes keep the same direction or coincide with the start at equality. Hold all comparison memberships fixed. Q is D at the recorded reference minus the average D at the substitutes. We contrast Q at cases and comparison ticks.

This difference has a simple interpretation. Give an endpoint 30 points for landing exactly on target, reduce by one per metre away and give zero beyond 30 m. Q is the observed score minus the fitted score. We keep the metre units of the underlying distances. A positive Q can coexist with a better score for one substitute. It does not identify a preferred depth or measure metres of deliberate approach.

## The three highlighted directions

After matching, the farther target scored higher in the two Mediterranean directions. Before matching it scored higher in all three. The table gives the matched gains in metres.

| A to B | Cases | Nearer | Recorded | Farther | Recorded minus mean substitute |
| --- | ---: | ---: | ---: | ---: | ---: |
| 253b to a | 51 | 2.535 | 5.972 | 7.008 | 1.200 |
| 253c to a | 40 | 1.876 | 3.501 | 3.890 | 0.618 |
| 140b to a | 93 | 5.076 | 6.711 | 6.393 | 0.977 |

These directions were selected in earlier work and cover only two recipients. The test included all directions. The first two dates reproduce the 440 cases at 436 distinct direction and tick combinations, and all 24 published distance contrasts within 0.00006 m.

## All dates

| Date | Cases | At least one endpoint inside 30 m | Q contrast in metres |
| --- | ---: | ---: | ---: |
| 2003-09-10 | 254 | 60 | +0.064 |
| 2018-05-20 | 186 | 30 | +0.138 |
| 2019-08-29 | 366 | 36 | +0.351 |
| 2021-08-03 | 17 | 3 | +0.824 |
| 2005-07-18 | 34 | 1 | −0.074 |
| 2019-09-12 | 239 | 9 | −0.079 |
| 2019-09-16 | 211 | 13 | −0.610 |
| Separate far comparison, 2017-07-05 | 79 | 1 | −0.081 |

Across the seven near dates, D at the recorded, nearer and farther depths was −0.093, −0.366 and +0.005 m. Their Q contrast of +0.088 m falls below the planned descriptive minimum of +1 m, is positive on four of seven dates against a requirement of five, and falls to −0.035 m without the 17 Azores cases. Only the comparison with the far pair passes. The five dates outside #3503 give +0.083 m.

In **1,155 of 1,307** cases both the recorded and fitted endpoint lay outside the 30 m band, giving zero case Q. Their matched controls may still contribute. A partial approach that stays outside the band can be biologically meaningful while scoring zero. These observations say little about such movement.

## Attempts to break the comparison

- Matching B's five-minute hunt phase gives −0.017 m. Also matching the initial gap in 30 m bins gives +0.082 m, but 734 cases then lack a comparison at least one minute away. The basic hunt and side match loses only three cases under this restriction and gives +0.086 m against +0.082 m using the original controls on those same cases.
- Counting a shared decision tick only once per direction gives +0.090 m on 1,287 cases. Shrinking the band to 15 m gives +0.168 m.
- Refitting on B's other hunts leaves 1,216 cases across all dates and gives +0.070 m against +0.072 m with the original fit on the same support. The 91 missing cases are on 12 September 2019.
- Moving A's clock by −20 and +20 s, then rebuilding eligibility, gives −0.071 and −0.052 m on 1,319 and 1,321 cases. These shifts change the sample too. They are sensitivity checks.
- An independent matched sum and the endpoint identity agree within 1e−7 m. Assigning the fitted endpoint everywhere gives zero. Forcing all case endpoints onto the target gives +27.199 m with comparison means rebuilt. This extreme synthetic check gives no estimate of sensitivity to small effects. A clean archive reproduced the complete output after line-ending normalization.

All dates were studied previously. The Dominica date overlaps S04. Repeated whales, overlapping minutes, shared case and control ticks, hunt selection, interpolation from later clicks, inferred clocks and uncertain source attribution remain. A tag's click list does not verify whose buzz it was, whether B heard it or whether a common prey layer affected both. No claim of causal response, new encounters or independent biological replication.

## Inputs and replay

Use the same three local files as [#2061](../theories/failed/towards-buzz.md) in directory `D`. The readers check their SHA-256 digests. Respect the linked terms and retain original files locally.

- [S429C](../SOURCES.md#s429c-click-times-of-tagged-sperm-whales), `clall.txt`, [Tiago A. Marques' analysis supplement](https://github.com/TiagoAMarques/SpermWhaleCueRates/blob/f35af43d1978877a95bf832dc5c2b2725512b377/SpermWhaleCueRatesSuppPub1.Rmd) and original annotation and field teams including DSWP.
- [S148M](../SOURCES.md#s148m-norwegian-minute-records), `Manuscript_mtab_etab.Rd`, [Saana Isojunno, 2020](https://doi.org/10.17630/73a5ddb2-78b0-4e99-a56b-6fc6c48e8a7b), CC BY 4.0, and the 2005 and 3S field teams. Used for time alignment and baseline selection.
- [S160W](../SOURCES.md#s160w-norway-2019-paired-tags), `Supplementary_data.Rdata`, [Wensveen et al., 2025](https://doi.org/10.1016/j.marpolbul.2025.117742) and the 3S-2019-OPS field and annotation teams.

Python 3.12, NumPy 2.3.5, pandas 3.0.1, rdata 1.1.0. Extract the Git blobs with original line endings. From this branch run

```sh
set -eu
: "${D:?Set D to the directory with the three input files}"
git fetch https://github.com/DenisSergeevitch/whales2human.git refs/pull/3503/head
rev=76f34b18fb0afb8e9908eb152d43238ea92d76e6
P=$(mktemp -d)
mkdir -p "$P/buzz-distance" "$P/buzz-hunt-control" "$P/towards-buzz"
for f in buzz-distance/score.py buzz-hunt-control/score.py towards-buzz/towards_buzz.py towards-buzz/other_dates.py
do
    git show "$rev:experiments/$f" > "$P/$f"
done
OPENBLAS_NUM_THREADS=1 python -IB experiments/buzz_depth_focus.py all "$P" "$D" > "$P/result.txt"
diff -u experiments/buzz-depth-focus.txt "$P/result.txt"
```
