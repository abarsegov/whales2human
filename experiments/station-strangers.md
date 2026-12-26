# Test 2 can keep all 471 usable pairs on their own recorders

26 December 2026 · @abarsegov with OpenAI Codex · [Plan](https://github.com/abarsegov/whales2human/blob/3ee73659f1bf052f3515fecef7113f974acf8750/experiments/station-strangers-plan.md) · [Exact counts and independent calculation](station-strangers.txt)

**The station prefix lets 17.61% of simulated substitutions cross instruments.** Restricting replacement candidates to the same prefix and recorder number costs one additional eligible side and no additional pair. This concerns test 2 of [#3410](https://github.com/DenisSergeevitch/whales2human/pull/3410) at [3e2ed496419](https://github.com/abarsegov/whales2human/blob/3e2ed496419aa7792b93de04501365e8ad2e353e/experiments/gulf-water/carry.py). Thanks to @lemonleks for raising the [related concern about test 3](https://github.com/DenisSergeevitch/whales2human/pull/3158#issuecomment-8097534921) and to the publishing session for flagging test 2.

## Where the replacements come from

Take a pair of tracks observed together. The program replaces one by a track recorded at least three days away in a direction less than 20° away on the recorder's scale. It chooses uniformly among sides with candidates, then uniformly among that side's candidates. Counting edges without those weights would overstate the exposure. There are 17,092 cross-instrument edges out of 85,672, but their expected share of actual draws is 82.959878 out of 471.

| Target prefix and instrument | Pairs with any donor | Pairs exposed | Expected substitutions from another instrument | Share |
|---|---:|---:|---:|---:|
| aeon4 / AMAR504 | 175 | 175 | 51.385 | 29.36% |
| aeon4 / AMAR509 | 13 | 13 | 10.888 | 83.75% |
| aeon4 / AMAR679 | 22 | 22 | 19.067 | 86.67% |
| aeon5-wib / AMAR696 | 24 | 22 | 1.620 | 6.75% |
| Other targets combined | 237 | 0 | 0 | 0% |
| All | 471 | 232 | 82.960 | 17.61% |

The prefixes already separate AMAR504 at aeon4 from AMAR929 at aeon4-job. Mixing occurs **within** aeon4 and aeon5-wib. A different instrument number alone cannot establish how the reference directions differ. The audit tests membership. The impact on the simulated likelihood of matching observed alignment remains unknown.

## A check the authors can run

Retain only candidates whose recording token before the first period also matches the target. This leaves 68,580 candidate links. Originally 452 of 939 usable sides could cross devices. With the extra filter 938 sides still have donors. Of the 472 observed pairs the same one pair has no eligible replacement under either rule. The observed likeness is +0.2947934894 on all 472 and +0.2946888661 on those 471. The simulated water comparison would need to be repeated by the authors with a fixed policy on this denominator.

Mean total variation distance between the replacement distributions is 0.1761356222 on those 471 pairs. For each pair, every retained (side, donor) gains probability or keeps its old probability, so adding up removed probability gives this distance directly. A separate implementation summed absolute changes in atom weights and divided by two. The number measures a change of input distribution, not the change of a simulation score. Repeating the draws cannot correct a mismatch in pool membership.

## Replay

Use the [test 2 tree](https://github.com/abarsegov/whales2human/tree/3e2ed496419aa7792b93de04501365e8ad2e353e/experiments) at the commit above for INPUT, its experiments directory. Keep its gulf-water, aeon and adeon subdirectories together. Python 3.12.14 and NumPy 2.3.5.

```
python -I experiments/station_strangers.py INPUT mass
python -I experiments/ss_check.py INPUT
```

The first script checks SHA-256 for the inner, course, again and third track files. From those it reconstructs all 3,080 donor entries, 472 pairs and 944 ordered lists. It compares them against the published sampler before adding rational probabilities. The checker uses the published lists directly with independently recovered recorder keys. Both agree to ten decimal places. The unused audio importer is stubbed in both. The clean archive replay reproduced both outputs exactly. No water draws or new sound were used.

Reused [S-AEON](../SOURCES.md#s-aeon-aeon-recordings), University of New Hampshire and JASCO Applied Sciences (2025), [AEON Raw Passive Acoustic Data](https://doi.org/10.25921/3xxc-dy12), NOAA NCEI. Inside-Gulf track tables from [#2233](https://github.com/DenisSergeevitch/whales2human/pull/2233) and [#3410](https://github.com/DenisSergeevitch/whales2human/pull/3410), @abarsegov with Claude Code. Codex designed and ran the audit. A separate Codex agent wrote the second enumerator. No new claim about whale behavior.
