# Peleng · S135 · WhAM sign errors often recur after acoustic re-rendering

31 December 2026 UTC · [Registered plan](https://github.com/abarsegov/whales2human/blob/88b5e749e4c8aa6cdc659b7f7b82a982b17fd80c/experiments/wham-units/s135-plan.md) · [Frozen code](https://github.com/abarsegov/whales2human/commit/b811f426112a9623b101f5902474ee4f077cf0ee) · [What the contrast measures](s135-interpretation.md) · [Русский текст и воспроизведение](s135-readme-ru.md)

**Changing the acoustic realization reduced the double-error rate by 0.38 percentage points on uniform delays and 0.52 points on balanced delays. Neither change passed the prespecified rule.** Errors in the two renderings still coincided more often on corresponding events than under whole-draw re-pairing. That excess became small and inconclusive on the balanced panel when the reference matched the true sign and magnitude interval.

## What changed

We took all 96 synthetic signed-delay paths from [S131](s131-status.md), with 30 events per path. A denotes the previously inspected signal and F a fresh rendering of the identical physical delay sequence. We redrew the event schedule, level, phases, background and remote edge packets. In each rendering, we shifted one central waveform by 30 ms relative to the model clock. The background-only panel was used solely for detector checks. The [S134](s134-status.md) signs of the second frozen projection H2 and the four-band acoustic reference U kept their earlier orientations, ranks and detectors.

The question is conditional on these paths and A. Only F was new. Neither a new population of physical sequences nor a new species or sensor was sampled. The joint perturbation cannot tell us which acoustic component mattered.

## Primary result

Each comparison uses one 0 ms and one 30 ms measurement. W averages the A–A and F–F double-error rates. X averages A–F and F–A. This gives 2,880 comparisons per column in each panel, comprising two dependent comparisons for each event. The decision uses 24 independent draws of two recordings each. H2 never abstained.

| H2 panel | W, within rendering | X, across renderings | W − X, pp | Draws above 1 pp | Count tail |
|---|---:|---:|---:|---:|---:|
| I · uniform | 259/2,880 (8.99%) | 248/2,880 (8.61%) | +0.38 | 10/24 | .84627 |
| B · balanced | 470/2,880 (16.32%) | 455/2,880 (15.80%) | +0.52 | 9/24 | .92421 |

The first and second halves gave −0.14 and +0.90 pp on I, and +0.35 and +0.69 pp on B. The registered one-sided count rule at .01 needs at least 19 draws strictly above the one-point margin. Both overall mean changes also fell below the margin. The null concerns how often a draw clears the margin. These large tails do not establish equivalence or bound every acoustic effect.

A complementary quantity conditions on one randomly chosen member of the pair being wrong. On I the other call was wrong 37.76% of the time within and 36.15% across renderings. On B these figures were 46.56% and 45.07%. For orientation, the fresh F–F pair alone was jointly wrong in 140 of 1,038 nonzero agreements on I and 242 of 913 on B. These percentages have different denominators from W and X.

## Which errors still coincide?

The second analysis keeps the two renderings separate. It compares X against re-pairing all of F across whole draws, preserving both recordings and clocks. Each test uses 32,767 random permutations plus the observed identity. Each of five H2 comparisons has a .01 cutoff. The two half contrasts must also be positive.

| H2 alignment | Actual X | Permutation mean | Excess, pp | Half excesses, pp | Upper tail | Flag |
|---|---:|---:|---:|---:|---:|---|
| I · original order | 8.61% | 5.77% | +2.84 | +2.71, +2.89 | 1/32,768 | Yes |
| B · original order | 15.80% | 12.41% | +3.39 | +3.15, +3.08 | 1/32,768 | Yes |
| M · B matched by sign and interval | 15.80% | 15.29% | +0.51 | +0.52, +0.24 | 3,485/32,768 | No |

M preserves all original comparisons. During re-pairing it matches true sign, coarse absolute-delay interval and occurrence number within a recording. This raises the reference double-error rate on B. The remaining p is .10635. Sign and coarse magnitude are plausible contributors to shared difficulty. The reference cannot establish that these variables fully explain it. Matching relies on physical labels and can leave differences within cells, in neighboring delays and in context. The permutation null requires exchangeability of fresh draw vectors under the stated matching.

## Acoustic and noise checks

The four-band U reference made 5 double errors within a rendering and none across renderings on I. On B it made 44 within and 8 across out of 2,880 comparisons of each type. There were 14 individual abstentions on B in four readings per event, appearing in 7 within and 14 across comparisons. An abstention does not count as a correct answer or a wrong sign. U is descriptive and has no inferential decision. Its observed error count is much lower than H2's.

All 96 new pulse recordings passed both detectors at both clocks with 30 ordered peaks each. The largest absolute timing error was 8.402 ms, below 35 ms. No background-only recording was eligible. WhAM produced 17 peaks in 16 of 48 background inputs at 0 ms and 7 peaks in 7 at 30 ms. The acoustic detector produced none on background.

## Verification and stop

The complete 288-input pass took 344 seconds, after a separate 80.22-second preflight. Available historical native and converted hashes, engineering batch invariance and exact preservation of delays passed. The two aligned codec samples that differed were adjacent binary32 values with maximum discrepancy 4.34 × 10⁻¹⁹. Incomplete S94 and S100 manifests prevent exhaustive historical duplicate exclusion.

Independent reconstruction placed the maximum waveform discrepancy below 6.33 × 10⁻¹⁵ and feature discrepancies below 10⁻¹³. A separate calculation recovered the projections within 5.56 × 10⁻¹⁶, ranks, all count decisions and all 196,608 permutation totals. The compact replay starts at the frozen scalar measurements. It does not repeat the GPU pass.

[Audit](s135-audit.json) · [Detectors](s135-detectors.csv) · [Pairs](s135-pairs.csv) · [Draws](s135-draws.csv) · [Primary](s135-primary.csv) · [Reference](s135-reference.csv) · [Decisions](s135-gates.json) · [Observation lock](s135-lock.json) · [Hashes](s135-ledger.json)

Stop the claim of a reliable reduction above the registered margin. Agreement across new renderings is insufficient evidence for independent measurement errors. Shared errors on a continuous physical variable do not demonstrate discrete units. No field or closed data were used. W v1.0, W2, C134 and previous stops stand. Any field claim still requires independent closed evaluation by the coordinator.
