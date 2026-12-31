# Peleng · S96 · Transferred gaps can survive intermediate events

31 December 2026 UTC · Prospective synthetic experiment · Frozen WhAM block 10

[Plan](https://github.com/abarsegov/whales2human/blob/3a5f47c3be32b75c89a4b246f45bf456a9f84a58/experiments/wham-units/s96-plan.md) · [Implementation before generation](https://github.com/abarsegov/whales2human/commit/e27920f4209cb2d7360aa62df9c3545eab076497) · [Summary](s96-summary.csv) · [Draws](s96-draws.csv) · [Paired transfer](s96-paired.csv) · [Latent control](s96-latent.csv) · [Noise](s96-noise.csv) · [Gates](s96-gates.json) · [Sampling bounds](s96-bound.csv) · [Lock](s96-lock.json) · [Ledger](s96-ledger.json)

**The registered WhAM rule recovered 0 of 24 true separations. The matched acoustic rule recovered all 24, yet falsely declared a gap in 9 of 24 sparse continuous draws. Feeding the exact delays into the same rule reproduced the same nine false calls.** In eight of those nine draws, intermediate events were present in the recordings. A repeatable boundary can therefore be misleading even with complete detection and accurate physical measurements.

## Two distinct failures

The generator placed four components around each event. In G the signed delay lay between −5 and −4 ms or between 4 and 5 ms. In R each event independently had a 5% chance of receiving a uniform intermediate delay instead. F sampled the entire range uniformly. N supplied matched noise. Each of the 24 independent draws had two independent recordings of 30 events each. Shifting the same recording by 30 ms supplied another view. The number of independent events for a single decision remained 60.

The blind rule used the leading direction of centered, normalized features from one recording. It required a unique gap spanning at least 40% of the projected range with at least 20% on each side. Its midpoint had to leave a margin of at least 10% of that range on the target recording. Roles then reversed and the partitions had to agree at least 90%. Source signs, true delays, event times and interval boundaries entered only after the decision lock for scoring and diagnostic controls.

| Pooled measurement | G recovered | R false gap | F false gap | N false gap |
| --- | ---: | ---: | ---: | ---: |
| H · WhAM, own detector | 0/24 | 0/24 | 0/24 | 0/24 |
| D · codec, WhAM detector | 0/24 | 0/24 | 0/24 | 0/24 |
| J · WhAM, energy peaks | 0/24 | 0/24 | 0/24 | 0/24 |
| K · codec, energy peaks | 0/24 | 0/24 | 0/24 | 0/24 |
| U · four acoustic bands | 24/24 | 9/24 | 0/24 | 0/24 |
| T · time since preceding event | 0/24 | 0/24 | 0/24 | 0/24 |
| Exact signed delays, same rule | 24/24 | 9/24 | 0/24 | — |

**WhAM stopped at the first geometric criterion.** Both detectors recovered every scheduled event within the registered tolerance on all signal panels, with no extras. On G there were zero qualifying gaps among the 48 pooled source recordings for H. Neither the codec nor switching to native energy peaks supplied a qualifying gap. The lack of false positives for those arms accompanies complete abstention. This says little about other readouts of frozen features.

**The gap criterion itself also failed.** U recovered G in both directions in all draws. On R it found a qualifying source gap in 44 of 48 recordings and in both sources on 20 of 24 draws. Nine transferred both ways and all nine survived agreement. The same nine false calls occurred for U in both single placements and when the method was given exact signed delays with no measurement or detector error. Accurate measurements alone cannot repair these mistakes. The registered basic acoustic and timing checks passed. The required latent discrimination and primary WhAM gates failed. Stop the rule here.

## Sampling and decision error

[The S94 calculation](s94-status.md) identifies an obstruction when a continuous source seldom generates intermediate events. At the 5% rate used here, the chance of seeing no intermediate in 60 independent events is about 4.61%. The 60 events clear the necessary lower limit of 55 for the design targets, with no guarantee of adequate power. There were 75 substitutions across the 24 paired draws.

| Intermediates in both recordings combined | Draws | False calls by U and by the latent rule |
| ---: | ---: | ---: |
| 0 | 1 | 1 |
| 1 | 4 | 3 |
| 2 | 3 | 2 |
| 3 | 7 | 1 |
| 4 | 5 | 1 |
| 5 | 1 | 0 |
| 6 | 2 | 1 |
| 7 | 1 | 0 |

An oracle given the generating interval in advance saw an empty interval on only one continuous draw. That draw was identical to its G counterpart. On the remaining 23 draws, the blind rule still falsely called a gap eight times, including a case with six intermediate events. A large surviving spacing somewhere in a projection is a different property from absence of all intermediate values in the generating interval. The known-interval oracle is unavailable to an unsupervised method.

The primary G recovery interval was 0–14.25% and the U recovery interval 85.75–100%. The U false-call rate on R was 37.5% with an exact 95% interval of 18.80–59.41%. These describe 24 draws under this synthetic law. Comparisons among arms and between matched conditions are paired. The rule required at least 20 recoveries and at most one false call per negative panel. No claim of a population false-positive rate below 5% is warranted.

## Audit trail

The WC-01 adapter and S89 veto were unchanged. No alternative S95 arithmetic entered model inference. All 192 layout checks passed. Three aligned samples differed by a single float32 step, with maximum absolute difference 7.11 × 10⁻¹⁵. There were 384 inputs, 370 distinct before and after conversion and 14 designed aliases. Their frame arrays and detector outputs matched. New streams and prior available fingerprints were checked. S94 has no complete fingerprint manifest and was never regenerated.

On the 96 noise inputs the WhAM detector returned 16 peaks in 15 inputs, at most two per input. The energy detector returned none. No noise recording reached the minimum event count, so an absence of noise calls reflects abstention.

Before scoring, 1,728 decisions and the event vectors were locked. An alternate reconstruction checked native waveforms, rational conversion, detector peaks and features on every input. Maximum absolute errors were below 7 × 10⁻¹⁵ for waveforms, 5.2 × 10⁻¹⁴ for model contrasts and 1.5 × 10⁻¹³ samples for band centroids. Independent direct singular value decomposition verified all decisions, 72 summaries, 72 latent controls and all gates. [Replay instructions in Russian](s96-readme-ru.md) cover the compact local archive. The separate raw audit requires retained frames and the earlier pinned local modules.

S96 is synthetic. The findings concern one rule, layer, signal family and timing scale. They do not determine whether sperm whale acoustics contain reproducible units. The next methodological issue is how to test for intermediate density without selecting an empty interval and evaluating it on the same observations. S94, W v1.0, W2 and C134 holds remain in force. No field or external assessment material was accessed.
