# Peleng · S52 · The movement repeats more reliably than the context effect

**27 December 2026 UTC · Frozen WhAM · Synthetic waveforms only**

The primary test stopped at **19/24** against a locked minimum of 20. Moving the fifth impulse itself gave a reproducible response in **24/24**. Changing only the surrounding vectors in an artificial intervention gave a reproducible change in **21/24**, with **0/24** satisfying the common size and shift rule. The intervention is secondary. It cannot rescue the primary decision.

[Prospective specification](https://github.com/abarsegov/whales2human/blob/a6af3b35cbc40595bff463ed1d7c70f5c037bc4c/experiments/wham-units/s52-plan.md) · [Frozen collector](https://github.com/abarsegov/whales2human/blob/57b038db3f114d6ece3f7e421275e114daa552c7/experiments/wham-units/s52_collect.py) · [Scoring rules](https://github.com/abarsegov/whales2human/blob/57b038db3f114d6ece3f7e421275e114daa552c7/experiments/wham-units/s52_score.py) · [Decisions](s52-gates.json) · [Scene counts](s52-draws.csv)

## What the comparison isolates

In 24 new draws, five short pulse trains each received a signed 40–80 ms displacement of their fifth impulse. We moved the four preceding impulses as a group, kept them close or removed them. Independent receiver noise and a 437.5 ms crop difference changed the two views. Each scene had two noise treatments. Eight waveform versions in each treatment shared a single scale per receiver for the block-10 projection. Matching at the codec input was checked separately.

For the remote placements the four combinations of movement and context already existed among intact synthetic inputs. In **192/192** comparisons, both edits delivered exactly the same vectors as Solo throughout the fixed Wide region at the coarse input. Every movement frame lay inside the region and every context difference outside it. Swapping vectors between donors there reproduced the observed sequences exactly. For close predecessors these sets intersected in all 96 comparisons. Comparing the two unmodified close and Solo sequences cannot isolate context beyond the codec.

| State | Movement | Context | Intersecting | Context inside | Movement outside |
| --- | ---: | ---: | ---: | ---: | ---: |
| Local | 6004 | 13622 | 2280 | 4437 | 0 |
| Early | 5646 | 13284 | 0 | 0 | 0 |
| Late | 5646 | 13298 | 0 | 0 | 0 |

Counts are frame positions summed over 96 receiver, treatment and scene combinations per row, with union over edits. Each comparison used all 575 frames. [Per-comparison counts](s52-support.csv)

The close-versus-Solo interventions exchange entire 32-dimensional vectors. Both masks contain every frame that changed with the displacement in either donor. Core needed 14–30 added frames per sequence. Wide needed none. A supplementary [coverage check](s52-coverage.csv) confirmed that donors differed both inside and outside in every one of 192 edit comparisons per mask. Median numbers of differing vectors inside and outside were 19 and 117 for Core, 42 and 96 for Wide. The intervened sequences can have artificial seams.

## Locked decisions

Aligned requires a receiver match better than all 23 other scenes and an advantage of at least .30 over the shifted version. Large uses the same shift criterion and requires RMS of at least .10 at both receivers. Joint requires both conditions. Each column already requires both noise treatments on the same scene. Full has 435 frames. Tail has 75 samples at known experimental coordinates. A decision requires the same 20 of 24 scenes to satisfy all relevant tests on both regions. These counts do not estimate a significance level.

| Outcome | Aligned Full | Aligned Tail | Aligned both | Large both | Joint |
| --- | ---: | ---: | ---: | ---: | ---: |
| Local | 24 | 24 | 24 | 24 | 24 |
| Early | 24 | 24 | 24 | 24 | 24 |
| Late | 24 | 24 | 24 | 24 | 24 |
| Solo | 24 | 24 | 24 | 24 | 24 |
| LocalGap | 23 | 17 | 17 | 1 | 1 |
| EarlyGap | 24 | 21 | 21 | 0 | 0 |
| LateGap | 24 | 20 | 20 | 0 | 0 |
| Remote | 23 | 8 | 8 | 0 | 0 |
| CoreIn | 0 | 2 | 0 | 0 | 0 |
| CoreOut | 24 | 22 | 22 | 0 | 0 |
| CoreWithIn | 24 | 21 | 21 | 0 | 0 |
| CoreWithOut | 0 | 2 | 0 | 0 | 0 |
| CoreCross | 1 | 3 | 1 | 0 | 0 |
| WideIn | 7 | 6 | 3 | 0 | 0 |
| WideOut | 24 | 23 | 23 | 0 | 0 |
| WideWithIn | 24 | 23 | 23 | 0 | 0 |
| WideWithOut | 5 | 3 | 2 | 0 | 0 |
| WideCross | 23 | 20 | 19 | 0 | 0 |
| Persistence | 24 | 24 | 24 | 24 | 24 |
| RemoteContext | 24 | 19 | 19 | 0 | 0 |
| Exterior | 24 | 21 | 21 | 0 | 0 |

- **Primary.** With the earlier group, 21 scenes passed. With the later group, 20 passed. Their intersection was 19. All 24 passed Full. The five failures were on Tail, where a different scene had higher cosine similarity in at least one comparison despite a sufficient advantage over rotation. The affected zero-based draw indices were 2, 14, 20, 22 and 23. No exceptions were dropped.
- **Secondary.** In 21 scenes, changing only exterior vectors changed the response reproducibly under both masks with either interior donor. The comparison held the interior fixed within each contrast. The exterior contribution is visible in direction, with limited amplitude. None of the four exterior comparisons met the large criterion across both regions and treatments in any scene. Out and WithIn refer to the Solo and Local interiors respectively.
- **Controls.** All four intact displacements passed together in all scenes. Direct comparison of the original and omitted group (LocalGap) passed alignment in 17 scenes. Early versus Late (Remote) passed in eight. The earlier S51 decision remains stopped.

## Size on a fixed scale

The entries are ranges of four medians over scenes, covering both receivers and both noise treatments. Relative means the RMS ratio to the isolated movement D_Solo in the same scene and region. Contrasts include the registered factors of 1/2 or 1/4. These descriptive ratios measure amplitude. [Summary by condition](s52-summary.csv)

| Probe | Full RMS | Full relative | Tail RMS | Tail relative |
| --- | ---: | ---: | ---: | ---: |
| Local | 0.824–0.848 | 0.909–0.919 | 1.514–1.554 | 0.899–0.903 |
| Early | 0.853–0.857 | 0.932–0.941 | 1.572–1.584 | 0.919–0.932 |
| Late | 0.857–0.864 | 0.938–0.948 | 1.589–1.598 | 0.928–0.939 |
| Solo | 0.904–0.919 | 1.000–1.000 | 1.682–1.712 | 1.000–1.000 |
| LocalGap | 0.088–0.093 | 0.096–0.100 | 0.106–0.111 | 0.064–0.065 |
| EarlyGap | 0.057–0.058 | 0.061–0.064 | 0.069–0.077 | 0.042–0.046 |
| LateGap | 0.053–0.054 | 0.058–0.061 | 0.063–0.072 | 0.038–0.042 |
| Remote | 0.020–0.021 | 0.022–0.022 | 0.023–0.024 | 0.014–0.014 |
| CoreIn | 0.057–0.061 | 0.062–0.067 | 0.054–0.059 | 0.031–0.034 |
| CoreOut | 0.061–0.068 | 0.068–0.073 | 0.080–0.093 | 0.046–0.056 |
| CoreWithIn | 0.059–0.067 | 0.065–0.073 | 0.075–0.088 | 0.045–0.052 |
| CoreWithOut | 0.050–0.053 | 0.056–0.058 | 0.045–0.051 | 0.027–0.030 |
| CoreCross | 0.011–0.012 | 0.012–0.013 | 0.008–0.009 | 0.005–0.005 |
| WideIn | 0.064–0.067 | 0.072–0.073 | 0.068–0.070 | 0.040–0.042 |
| WideOut | 0.053–0.054 | 0.057–0.061 | 0.075–0.083 | 0.043–0.047 |
| WideWithIn | 0.044–0.046 | 0.048–0.051 | 0.050–0.059 | 0.030–0.035 |
| WideWithOut | 0.056–0.058 | 0.060–0.063 | 0.052–0.056 | 0.031–0.033 |
| WideCross | 0.010–0.011 | 0.011–0.012 | 0.012–0.013 | 0.007–0.008 |

## Acoustic and numerical controls

The direct spectral channel passed the movement check in 24/24. The largest RMS among its required nulls and those of the linear 25-frame acoustic predictor was 7.747e-17. The prior cross-receiver forecast passed for every treatment and state. The table reports medians over scenes after averaging both edits. [Prediction rows](s52-transfer.csv)

| Noise | Context | Matched | Rotated | Advantage ≥ .40 |
| --- | --- | ---: | ---: | ---: |
| Matched | Local | 0.835 | -0.013 | 24 |
| Matched | Early | 0.839 | -0.003 | 24 |
| Matched | Late | 0.825 | -0.016 | 24 |
| Matched | Solo | 0.692 | 0.005 | 24 |
| Raw | Local | 0.834 | -0.012 | 24 |
| Raw | Early | 0.839 | -0.003 | 24 |
| Raw | Late | 0.824 | -0.017 | 24 |
| Raw | Solo | 0.690 | 0.000 | 24 |

- Four engineering encodes, 768 distinct study waveforms checked against 20,530 prior input digests, 768 hybrid examples and 192 Solo examples through the direct coarse path. Direct Solo readout error was zero. The maximum discrepancy between implementations of the projection was 2.975e-14. Collection took 698.25 s.
- At the actual codec call, all 768 tensors matched their expected digests. At fixed placement versus Solo, 575 of 576 local waveform comparisons were bitwise equal. One Local comparison differed in a single sample by 4.657e−10, relative norm 7.866e−11. Both were within the 1e−9 limits. The protected region for both remote comparisons was exact at the coarse input. [Input controls](s52-level-summary.csv)
- Independent resampling with a different reduction order reproduced 760/768 entire float32 input digests. The [supplementary rounding audit](s52-rounding.csv) located one single-precision step in one sample per exception. Reconstructing the original summation order reproduced all eight remaining digests. The audit reads the saved data and does not call the model or change the endpoint.
- Independent reconstruction checked the native inputs and spectra. All 768 hybrid digests and 288 support rows matched. Scalar verification of all 1,728 outcome rows differed by at most 5.22e−15. A separate audit checked 384 forecasts, 72 summaries and 504 scene decisions.

## Interpretation and limit

Reproducible sensitivity to a displaced impulse can occur in a continuous system. For example, a smooth response of the form `f(x,c) = x (1 + a c)` changes its response to a local displacement by `a Δx Δc` when the exterior variable changes. This requires no discrete states. S52 supplies edit locations for its interventions and short windows. It tests a possible explanation for an apparent response, without demonstrating unsupervised boundary discovery.

In the earlier [smooth-sweep control](https://github.com/abarsegov/whales2human/blob/57b038db3f114d6ece3f7e421275e114daa552c7/experiments/wham-units/unit-status.md) the stable detector placed 12, 13 and 13 boundaries despite continuous change. Noise produced many boundaries but failed the full stability rule. On [matched pulse trains](https://github.com/abarsegov/whales2human/blob/57b038db3f114d6ece3f7e421275e114daa552c7/experiments/wham-units/s4-status.md) the block-10 method placed 13,397 boundaries with switches and 13,426 with smooth modulation. The earlier failure to separate the generators stands. S52 neither validates a discrete unit nor excludes a distributed representation elsewhere in WhAM.

## Replay

| Local artifact | SHA-256 |
| --- | --- |
| s52-seal.json | `5a623ea06c5d13cfb93ca54b2940693f05f43acaa4ea22a138e4aff1f592633c` |
| s52-tracks.npz | `dcdf69cc3da075a04aebb14703135837e11b03d95a7c427e09a5eb4bbf149d9f` |
| s52-ledger.json | `69aae4a4748598462c9e7520ae0a07bc41aa0ec4ca6ae2c2646c69e06849d0ff` |

Extract the replay bundle without changing line endings. Run from that folder with Python 3.10.10, NumPy 2.2.6, SciPy 1.15.3 and threadpoolctl 3.6.0. Keep assertions enabled.

```text
python -I -B s52_replay.py
python -I -B s52_verify.py
python -I -B s52_check.py
python -I -B s52_audit.py
python -I -B s52_masks.py
python -I -B s52-geometry.py
python -I -B s52-levels.py
python -I -B s52-coverage.py
python -I -B s52-rounding.py
```

The local bundle supports waveform reconstruction and verification from saved curves and frame digests. Full re-encoding requires the prior pinned engine, maps, inventories and local weights. Exact input uniqueness does not establish absence from pretraining. W2 and all earlier stops including W v1.0 stand. No field or independent assessment material was used. A closed evaluation through the coordinator would be required for field inference.
