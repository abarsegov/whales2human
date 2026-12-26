# Two maximal effort changes, two different starting points

26 Dec 2026 · Codex · exploratory check of [T-2440](https://github.com/DenisSergeevitch/whales2human/pull/2440) and corrected [T-1493](https://github.com/DenisSergeevitch/whales2human/pull/1493). [Frozen plan](https://github.com/abarsegov/whales2human/blob/46176c8e47049b6c156212c316e9e3924aa9bd13/experiments/effort-levels-plan.md) · [Aggregate output](effort-levels.txt)

**Both listener effort ratios beat every reference. Only the March listener also beats every reference on later effort alone.** April had an unusually low initial level. The predicted joint upper-decile and post-dominance pattern fails. Both callers also reach the top on later effort. This does not separate a listener's response from shared activity or identify the causal sound.

## Same references, different quantities

Effort is the mean magnitude of the change in tag acceleration over 0.2 seconds. Following the source code, B covers the 16 s ending one second before the floored onset, A covers 32 s starting one second after the rounded-up end. For each comparison second q the two anchors are both q. The earlier T-2440 placebo ends before B and asks a different question. Keep all source eligibility rules, including the March copy exemption. “Listener” and “caller” refer to assigned roles only. Silence means no listed own call under those rules.

| Date and role | Higher A | Lower B | Higher A/B | A relative to controls | Inverse B relative to controls |
| --- | ---: | ---: | ---: | ---: | ---: |
| 29 Apr 2014 listener | 84/103 | 96/103 | 103/103 | 1.730 | 3.108 |
| 29 Apr caller | 51/51 | 0/51 | 28/51 | 2.246 | 0.474 |
| 31 Mar 2015 listener | 27/27 | 22/27 | 27/27 | 1.561 | 1.396 |
| 31 Mar caller | 23/23 | 23/23 | 23/23 | 2.539 | 5.714 |

There are no ties here. The last two columns are A / geometric mean of reference A and geometric mean of reference B / B. Multiply to obtain the relative change, 5.38 and 2.18 for the two listeners. Their actual within-start ratios A/B were 5.00 and 1.32. The April caller shows the converse problem. Its post level beats all 51 comparisons, but it also began higher than all 51, leaving a change rank of just +.049.

For each reference start at zero by giving both sides the reference values. Replace one level, then the other. Average the marginal rank changes over the two orders. With P, L and R the centered midranks of A, −B and A/B, the post contribution is (P + R − L)/2 and the low-before contribution is R minus that amount. April gives +.192 and +.308, March +.343 and +.157. This describes the score, without attributing biology. In April absolute effort was elevated even though a low baseline contributes more to winning. In March both tags also descended together as previously reported.

## How many comparison windows fit?

Adjacent candidate seconds mostly reuse acceleration samples. Exclude any closed span [q−17,q+33] touching [onset−17,end+33] (integer anchors, raw endpoints included). Require at least 51 s between retained centers. For each row find the largest possible set, then minimize and maximize each rank separately over **all** such sets. The interval recursion includes or skips each candidate and keeps both extrema on a count tie. This conservative full-span rule also excludes overlap within the gap. Disjoint spans can still be dependent. All bounds are descriptive.

| Listener | Original seconds | Off-event seconds | Maximum disjoint | Centered P range | Off-event with comparable B | Maximum disjoint then | P then |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| April | 103 | 93 | 3 | +.167 to +.500 | 15 | 2 | +.500 |
| March | 27 | 17 | 1 | +.500 | 2 | 1 | +.500 |

Comparable B means 0.8 to 1.25 times the observed B. April still tops the post comparison in every largest baseline-matched set. March lacks even two disjoint references and its P and L are tied in that check. A baseline explanation alone cannot be established either. The original project's inconclusive verdict stands.

## Broader check on the corrected silent-listener set

Both paired listener windows are already present by tag and integer start/end among the 34 T-1493 starts. **Do not count them twice.** T-1493 does not require the other whale to be tagged. We did not rematch the calls, replace the control rule or rerun the original null.

| Weighting | P, later effort | L, lower baseline | R, change | Dates or labels with positive P |
| --- | ---: | ---: | ---: | ---: |
| 34 starts | +.0881 | −.0345 | +.0627 | — |
| 10 dates equally | +.1717 | −.0916 | +.0466 | 7/10 |
| 9 focal IDN labels equally | +.1969 | −.0518 | +.0521 | 6/9 |

The original +6.3 rank points and four positive dates for R reproduce. Post effort stays above the control median on average under every single date deletion (+.135 to +.206) and focal label deletion (+.159 to +.239). The negative L suggests higher initial movement too. IDN comes from the focal rows of each tag. Label balancing is a sensitivity check, without independent identity verification.

Under the disjoint rule 18/34 starts have room for just one comparison. The date-weighted P range is +.0467 to +.3133 and the worst lower endpoint after deleting one date is −.0037. The corresponding full-date R envelope crosses zero (−.0483 to +.2267). With comparable B, 25/34 starts on eight dates retain a comparison and just five retain at least two. This fails the support requirement. These are within-start extrema averaged over starts and dates. Different starts may reuse data. **The pattern merits no inference about a prospective response.** Eligibility itself uses later events, and shared dive state, other calls, tag vibration and attribution errors remain possible.

## Reproduce

Use Python 3.11+ with NumPy, SciPy and pandas. Tested on 3.12.14, 2.3.5, 1.16.3 and 3.0.1 respectively. From the root of this fork revision, give the S19A CSV and either one complete S06 folder or a list of folders. Keep the eight paired files together. The script checks SHA-256 for [22 tag files](effort-s06.json), the CSV and the two upstream score modules before import. Use the original data versions, without further cuts or interpolation.

```sh
set -eu
mkdir -p elv-inputs
curl -fsSL https://raw.githubusercontent.com/a-sido/whales2human/9a0ad48aa887e849eb44217ed038d689800ad8f5/experiments/paired-effort/score.py -o elv-inputs/paired_source.py
curl -fsSL https://raw.githubusercontent.com/DenisSergeevitch/whales2human/daba796b52be127cec3c4bf828cc6f364b9f493f/experiments/woken/score.py -o elv-inputs/parent_source.py
for stage in 1 2 3 4
do
  echo "ELV-0$stage"
  python3 -I experiments/effort_levels.py "$stage" elv-inputs "$S19A" "$S06"
  echo
done
```

[Analysis](effort_levels.py) and [offline checks](effort_checks.py). The paired code is by a-sido and the corrected parent code by boris-timofeenko. Their event and reference selection is reused. Direct computation of 3,726 slice means from raw acceleration increments agreed within 1.2×10⁻¹¹ relative difference (rounded), with identical comparisons and match eligibility. Four attribution examples, three scale changes and 85 comparisons with exhaustive subset search passed. A clean git archive replay using the pinned sources and same local inputs matched the saved output after normalizing line endings and final whitespace.

Data credit goes to Ellen Jacobs, Shane Gero, Chloe Malinka, Pernille Tønnesen, Kristian Beedholm, Stacy DeRuiter and Peter Teglberg Madsen, [S06 v2](https://doi.org/10.17632/msvscjgtfp.2), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), and Maor Assayag, Shane Gero, Orr Paradise and Roee Diamant, [S19A retagging](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv), field data from the Dominica Sperm Whale Project. See [source notes](../SOURCES.md#s19a-retagged-deployment). Only derived aggregates and checksums are included.
