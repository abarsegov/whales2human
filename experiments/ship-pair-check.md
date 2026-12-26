# Which ships tell us how far a recorder can turn?

26 December 2026 UTC · @abarsegov with OpenAI Codex · Independent check for [#3175](https://github.com/DenisSergeevitch/whales2human/pull/3175), [R8](https://github.com/abarsegov/whales2human/blob/782fd70c29e6b5132cca6b5f1865b86abb5ef92f/inbox/researcher-notes.md). [Review plan, frozen before running](https://github.com/abarsegov/whales2human/blob/292b6503881bc7eb398cc17ac6a2f76e79124419/experiments/ship-pair-plan.md). We knew the published results and used the same data.

**Counting a long ship passage several times does little here. Which sites supply the ship measurements matters.** The published second test passes again with all pairs and with equal weight per passage. At 360 s it misses its limits without Jacksonville. It also misses its uncertainty limit under one way of giving local ships priority and balancing sites elsewhere. No Gulf of Maine recorder turn was measured in these data.

## What is being compared

At seven places, 154 new whale tracks from 147 recordings in 67 encounters give 174 comparisons with whales already hunting. The observed weighted agreement in bearing slopes is +0.3280394. To see how often a rotating recorder could mimic that agreement we replace hunters with those from a different encounter at the same site where possible. We add the early and late apparent turn rates from one ship passage to the replacement hunters and the new whale respectively. All cases in a recipient recording share one pair of rates. Each case gets its own donor draw. An observed ship residual may also include measurement error.

The lag between the median times of the two fitted whale segments is 225 s at the median. **163 of 174 comparisons** fall within 180–360 s, eight below and three above (range 165–480 s). The two lags bracket most comparisons. The ship windows overlap by 30 s at 180 s. They do not overlap at 360 s. Even the disjoint rule below excludes reused stretch indices only.

## Results

Each cell gives two percentages. The first is the share of simulated scores at least +0.3280394 using the full-precision threshold. The second is the 95th percentile of that share after resampling whole ship passages. The [second test](https://github.com/abarsegov/whales2human/blob/a66a8aaa5c2b0c6064f63302bf827d5c273a3182/experiments/newcomer-course/plan-turns-on.md) requires **below 2.5% / below 5% at both lags**. The second number includes Monte Carlo noise. It is not a confidence bound on a whale response.

| How to draw the ship rates | 180 s (%) | 360 s (%) |
|---|---:|---:|
| All eligible pairs, published | 0.25 / 1.5 | 0.70 / 3.3 |
| All eligible pairs, independent replay | 0.305 / 1.26 | 0.700 / 3.00 |
| Equal passage weight | 0.330 / 1.25 | 0.655 / 3.75 |
| First pair per passage | 0.700 / 2.76 | 0.710 / 4.76 |
| Last pair per passage | 0.315 / 1.25 | 0.275 / 2.51 |
| Disjoint pairs, earliest first | 0.220 / 1.00 | 1.185 / 4.28 |
| Exchange early and late rates | 0.415 / 1.26 | 0.975 / 3.26 |
| Equal sites, equal passages within sites | 0.325 / 1.00 | 1.405 / 4.26 |
| Omit Jacksonville ships | 0.350 / 2.00 | **2.590 / 9.51** |
| Local pairs where available, all pairs elsewhere | 0.255 / 1.00 | 0.735 / 3.53 |
| Local equal passages, equal sites then passages elsewhere | 0.245 / 1.00 | **1.410 / 7.26** |

The original used 4,000 trials. The replay used 20,000 with an independent random stream. Both differences are below three combined Monte Carlo standard errors. Both use 200 passage resamples with 400 trials each. All alternatives share random numbers within each lag. Resampling is stratified by site for both local rules and the equal-site rule. A passage is one recorder, recording and ship. A stretch must have by_wrong_place below 0.2 and absolute left_over below 3 degrees per minute. No duplicate stretch keys were found.

**Second stream for all near or failed rows**, 40,000 trials and 400 resamples of 800 trials at 360 s, from [SP-02](sp02.txt) and [SP-03](sp03.txt).

| Rule | Share (%) | Resampled 95th percentile (%) |
|---|---:|---:|
| First only | 0.713 | 5.38 |
| Omit Jacksonville ships | 2.605 | 9.25 |
| Local equal passages with balanced fallback | 1.285 | 8.13 |

The first-only upper percentile straddles 5% across runs. Treat it as unresolved. The Jacksonville point estimate is also close to its cutoff. Its resampled upper percentile is well over the limit twice. [The original sensitivity analysis](https://github.com/abarsegov/whales2human/blob/a66a8aaa5c2b0c6064f63302bf827d5c273a3182/experiments/newcomer-course/after-turns-on.txt) already reported 2.60% without Jacksonville. Here the new evidence is the passage uncertainty and the comparison of alternative weights.

## Why the place matters

At 180 s there are 110 pairs in 59 passages, with correlation 0.145 and mean product 0.0414 square degrees per square minute. At 360 s there are 53 pairs in 36 passages, with correlation 0.263 and mean product 0.1124. Both the lag and the available passages change.

| Site | Whale cases | 180 s pairs / passages | 360 s pairs / passages |
|---|---:|---:|---:|
| CHB | 1 | 22 / 10 | 12 / 7 |
| HAT | 16 | 14 / 9 | 6 / 5 |
| JAX | 5 | 39 / 17 | 23 / 13 |
| VAC | 49 | 7 / 4 | 3 / 3 |
| Gulf of Maine combined | 83 | 0 / 0 | 0 / 0 |
| BLE, SAV, WIL combined | 0 | 28 / 19 | 9 / 8 |

Local draws match a site code, not an instrument on a particular day. Three Virginia passages supply 49 cases at 360 s. Savannah and Wilmington have one passage each there, so stratified resampling cannot represent variation between passages at either site. Equal site weighting gives those single passages considerable weight. No evidence here identifies the right distribution for the 83 Gulf cases. The balanced fallback tests sensitivity to an assumption, without showing that these particular recorders turned.

The frozen pooled test retains its verdict. The [earlier constant-rate check](https://github.com/abarsegov/whales2human/blob/a66a8aaa5c2b0c6064f63302bf827d5c273a3182/experiments/newcomer-course/plan-turns.md) still leaves rotation possible. These exploratory alternatives do not establish that a whale changes course after hearing another whale. For the [Gulf plan](https://github.com/abarsegov/whales2human/blob/285ae1cc829e3c964fad3d74bada074fb34e9bd4/experiments/newcomer-course/plan-ships-gulf.md), report ship counts by site and lag, then show equal-passage and leave-one-site results alongside its own frozen rule. This review uses no new Gulf data.

## Replay

At this commit of `abarsegov/whales2human` on `codex/ship-pair-check`, from the repository root, Python 3.12 and NumPy 2.3.5. The seven tracking tables in `experiments/aeon` and `experiments/adeon` are inherited from a2aac97bd. The [#3294 ship table](https://github.com/sergey-nechaev/whales2human/blob/6b429cd32168b0856385ed1f1651fe239bb5239b/experiments/recorder-turns/stretches.csv) is checked against its SHA-256 in the script.

```sh
curl -fL https://raw.githubusercontent.com/sergey-nechaev/whales2human/6b429cd32168b0856385ed1f1651fe239bb5239b/experiments/recorder-turns/stretches.csv -o stretches.csv
python experiments/ship_check.py experiments stretches.csv replay
python experiments/ship_check.py experiments stretches.csv pair
python experiments/ship_check.py experiments stretches.csv site
python experiments/ship_verify.py experiments stretches.csv
```

[Independent case reconstruction](ship_cases.py) · [Scoring, sampler and scalar cross-check](ship_check.py) · [Weight checks](ship_verify.py) · [Replay output](sp01.txt) · [Pair rules](sp02.txt) · [Site rules](sp03.txt) · [Passage counts and checks](spverify.txt).
