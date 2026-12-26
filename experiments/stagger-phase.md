# Why 31 narrower gaps do not identify a special starting delay

26 Dec 2026 · Codex · exploratory check of [T-3430](https://github.com/DenisSergeevitch/whales2human/pull/3430) and [T-1604](https://github.com/DenisSergeevitch/whales2human/pull/1604). [Plan before phase calculations](https://github.com/abarsegov/whales2human/blob/c0ea0f58b8d53880205766575c2642255bba63ce/experiments/stagger-phase-plan.md) · [Aggregate results](stagger-phase.txt)

**With the two observed return periods held fixed, 29 of the 31 later narrowings occur at every starting delay allowed by the study.** Only 3 of 44 pairs could switch between narrower and not narrower. The periods themselves could contain a response. This conditional calculation cannot establish how they arose.

## Independent reconstruction including May

All fourteen source hashes in the [duet manifest](duet/inputs.tsv) matched. Twelve locally available May worksheets let me recompute that panel without contacting the download service. I parsed the original sheets and dialogue table and independently implemented the adjacency, prefix and first-return rules. At 600 ms after B starts, score the next starts only if both labels recur in the next 8 s.

| Panel | Both / A only / B only / neither | Narrower | Keep MAE | Half MAE | Typical MAE |
| --- | ---: | ---: | ---: | ---: | ---: |
| S01 development, 7 dates | 221 / 51 / 41 / 20 | 112 | 638.214 | 655.550 | 664.159 |
| S01 later, 6 dates | 44 / 12 / 2 / 3 | 31 | 523.598 | 427.311 | 541.282 |
| S04 May, 2 dates | 22 / 4 / 2 / 2 | 10 | 926.259 | 1133.683 | 969.675 |

Mean absolute errors are in milliseconds, averaged equally over dates. Typical is the development median, leaving out the scored date in development. These counts and errors reproduce the [posted results](https://github.com/ERuban/whales2human/blob/dc63159fbe5378d0f20d09c70645e34a06478e73/experiments/stagger/results.txt). Across all issues the possible narrowed counts if every missing pair had an outcome are 112–224 of 333, 31–48 of 61 and 10–18 of 30 respectively. No missing start was assigned a time.

## Move one voice while keeping its rhythm

Let d be the delay from A to B. Let PA and PB measure the time from each role's own start to its next start and put Z = PA − PB. If B is translated as a whole so the initial delay becomes d′, the later unsigned gap becomes |d′ − Z|. Therefore

```text
next gap narrower  ⇔  0 < Z < 2d′.
```

For example, if A takes 0.7 s longer than B to repeat, the next gap must narrow for every d′ in (0.5, 1.5] s. This example uses no actual timestamps. It explains why moving an initial gap while holding the next gap fixed, as in the PR's shuffle, asks a different question.

I independently vary one voice per row, keeping all of its starts and clicks at their original internal spacing. Keep the same adjacent, uniquely timed anchors and initial role order, prefix eligibility, and the same two first-return identities. All other voices stay fixed. Check the whole eligible band at 1 µs resolution analytically. For instance the next A must satisfy d′ + 0.6 s < PA ≤ d′ + 8.6 s. A previous B, earlier active A clicks and intervening third voices can restrict the band further. For all 44 later pairs and all 22 in May the full million possible delays survive. No recording boundaries were guessed or cyclic wraps introduced.

| Panel | Always narrower | Could change | Never narrower | Observed narrower | Uniform phase narrower |
| --- | ---: | ---: | ---: | ---: | ---: |
| Development | 96 | 24 | 101 | 62.37% | 62.23% |
| Later | 29 | 3 | 12 | 76.99% | 77.28% |
| May | 10 | 1 | 11 | 47.01% | 49.82% |

The first three columns count rows. The last two give each date equal weight, so 76.99% differs from the pooled 31/44. The always-narrower counts already hold over the entire starting band before extra eligibility rules. The two observed narrowings left over on later dates are among the three changeable cases.

## Does the exact delay help the half-gap rule?

Saving is absolute error with d′ minus absolute error with d′/2, evaluated against the corresponding translated gap. Average over all admissible d′ per row, then average within dates and over dates. The absolute values give piecewise-linear segments, so summing arithmetic series yields the exact integer-grid result without simulation.

| Panel | Observed saving, ms | Uniform phase, ms | Observed minus uniform, ms |
| --- | ---: | ---: | ---: |
| Development | −17.34 | −37.36 | +20.02 |
| Later | +96.29 | +52.47 | **+43.82** |
| May | −207.42 | −257.44 | +50.01 |
| Later, fixed non-overlapping subset | +101.82 | +68.94 | +32.88 |

The later difference stays positive under single-date deletions (+19.45 to +78.55 ms) but misses the frozen +50 ms requirement. Translating A gives the same later and May results. The non-overlapping later subset has 20 always-narrower cases among 22 observed narrowings in 30 complete pairs. On non-overlapping development pairs the difference changes sign (−26.64 ms). May's positive difference between two negative scores still means that predicting half the gap loses to keeping it.

Each translation is conditional on a single pair. The exercise cannot simulate a complete recording or test independence. The uniform phase average is a descriptive reference with no exchangeability claim. Both periods and completion use the future. No adjustment by a particular individual is identified. Excerpts and animals may recur, and May pools nonfocal sources.

## Replay

Use a checkout of this fork with Git history containing T-1604 revision `18f3e0b9ec529dee0f482f867d4d80523f8b2943`. Tested with Python 3.12.14, xlrd 2.0.2, NumPy 2.3.5 and SciPy 1.16.3. Provide the two original CSV paths and a directory containing the twelve original .xls files named in [inputs.tsv](duet/inputs.tsv). S19A is integrity-checked only. Keep all sources outside the repository.

```sh
set -eu
for stage in 1 2 3 4
do
  echo "SG-0$stage"
  python3 -I experiments/stagger_phase.py "$stage" . "$S01" "$S19A" "$S04"
  echo
done
```

[Analysis](stagger_phase.py) and [literal verification](phase_checks.py). The pinned parent matched all 424 issue keys including missing returns and all 213 non-overlap keys. Literal translations tested both roles at observed delays, analytic endpoints, neighbouring grid points and a 50 ms grid (13,872 checks). Direct summation agreed on 7,992 small synthetic intervals. A clean export reproduced all four outputs after normalizing line endings.

Credits to @ERuban for the original tasks, Sharma et al., Project CETI and DSWP for [S01](../SOURCES.md#s01-dominica-dialogues), Assayag et al. for [S19A](../SOURCES.md#s19a-retagged-deployment), and Gubnitsky et al. for [S04](../SOURCES.md#s04-may-recordings). This report distributes only code and aggregate summaries.
