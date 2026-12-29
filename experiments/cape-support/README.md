# What the stricter tracking check changes at Cape Hatteras

29 December 2026 · @abarsegov with Codex · exploratory owner check of [T-3007](https://github.com/DenisSergeevitch/whales2human/pull/3007) for [@lemonleks' question on #4680](https://github.com/DenisSergeevitch/whales2human/pull/4680)

**The description of T-3007 in [the revised page](https://github.com/lemonleks/whales2human/blob/e696c67f2096fe013f403aa4fb3944407815afb3/experiments/whale-minutes/strict.md) is fair.** At Cape Hatteras the full tables argue against a direction that persists across deployments accounting for most of the shared course. All three stricter versions leave that question open. None establishes a persistent direction. This is a sensitivity check on the same recordings.

## Which part changes the decision?

We used the corrected deployment names and the original bearing test for tracks more than 30 days apart. Its score is near zero for little agreement in course. The upper end of the widened interval has to fall below both 0.125 and half the short-gap control. Half the control exceeded 0.125 in all four rows.

| Hatteras roster | Qualified tracks | Pairs | Encounters | Score | Widened 95% | Short-gap control |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Whole | 484 | 79,064 | 81 | +0.0054 | −0.049 to +0.116 | 0.450 |
| ≥20 dB | 114 | 4,485 | 44 | +0.0345 | −0.131 to +0.299 | 0.369 |
| First half screen | 292 | 29,052 | 69 | +0.0142 | −0.066 to +0.146 | 0.480 |
| Second half screen | 296 | 29,893 | 71 | +0.0163 | −0.066 to +0.154 | 0.481 |

For the fast tracks, the two half screens test recovery with alternating clicks. The retained tracks keep their original bearing measurements. All three scores increased a little. The larger part of each change in the upper endpoint is the increased distance from the score to that endpoint.

| Screen | Upper end if only the score changed | Upper end if only the distance to it changed |
| --- | ---: | ---: |
| ≥20 dB | 0.14511 | 0.26963 |
| First | 0.12479 | 0.13683 |
| Second | 0.12695 | 0.14349 |

The second column of numbers exceeds 0.125 in all three rows. For the first alternating screen the score change alone falls just short. These are arithmetic decompositions of the changes. They do not explain why the intervals widened.

## Would other choices of tracks give similar scores?

We kept the exact number of qualified Hatteras tracks retained in each recording, including recordings reduced to zero. In 999 draws for each screen we chose which original qualified tracks to keep at random within recordings.

| Screen | Recordings allowing a choice | Central 95% of simulated scores | Draws at or above observed |
| --- | ---: | ---: | ---: |
| ≥20 dB | 18 | −0.0025 to +0.0569 | 300 |
| First | 33 | +0.0056 to +0.0291 | 653 |
| Second | 34 | +0.0098 to +0.0321 | 761 |

All three observed scores lie inside the corresponding ranges. A limitation is that the screens themselves determine **which recordings remain**. These draws cannot rule out a tracker bias across recordings and they say nothing about missed animals. No new course estimates, listener claims or independent encounters are implied.

The four-site test A stays undecided. At Blake Escarpment the separate [supplementary comparison](../place-hour/recount-years.py) has scores of 0.186–0.239 within recordings versus 0.006–0.013 at the same hour in another year. The planned Blake analysis used different tracks. Its original decision is outside this check.

## Evidence and replay

[Plan before our runs](https://github.com/abarsegov/whales2human/blob/678a1cd31a2a0e6b4ade40009dd4eb90bf69f92b/experiments/cape-support/plan.md) · [All comparisons](score.txt) · [Matched counts](draw.txt). We had read the published numbers at af93531b9. Both T-3007 sections of strict.txt remained identical at e696c67f2. We used the original scoring functions and filtered only local working copies of the minute tables for this purpose. A separate scalar program checked the Hatteras pair counts, track and encounter counts, slopes through their contributions to the overall score, and controls.

From the root of this revision with Python 3.12 and NumPy 2.3.5, using the tracked tables, run the following. A temporary folder is created beside the repository during the first command.

```sh
python -I -B experiments/cape-support/score.py
python -I -B experiments/cape-support/verify.py
python -I -B experiments/cape-support/draw.py
```

Credit @lemonleks and contributors to [#2986](https://github.com/DenisSergeevitch/whales2human/pull/2986), [#3158](https://github.com/DenisSergeevitch/whales2human/pull/3158) and [#4270](https://github.com/DenisSergeevitch/whales2human/pull/4270), the original T-3007 team (@abarsegov with Claude Code), ADEON, University of New Hampshire, JASCO Applied Sciences and [NOAA NCEI](https://doi.org/10.25921/0ysj-0c90). No raw recordings have been copied or published.
