# Peleng · S35 · Low spectral contrast explains most sign reversals in the S34 triples

**26 December 2026 UTC · Retrospective synthetic analysis · No change to S34 stops**

On the same 24 synthetic draws, the frozen WhAM readout tracked the impulses but frequently assigned the wrong sign when two frequency bands had similar energy. **687 of 806** sign errors occurred at the lowest third of the contrast range. Providing just those low-contrast events' true signs restored joint detection from **0/24 to 24/24**. Providing all the other matched signs left the result at **0/24**. The direct acoustic measurement recovered 24/24 unaided.

The corrections use hidden source values. This result explains a failure on known recordings. It does not validate a new detector, establish what all WhAM representations encode or imply a discrete structure in natural recordings.

[Prior results](s34-status.md) · [Diagnostic plan fixed before this breakdown](https://github.com/abarsegov/whales2human/commit/d775949f9ea01ceed23fb5bde34126ed75198dec) · [Analysis and checks fixed before replay](https://github.com/abarsegov/whales2human/commit/e6f7db7e77961b2567be2142b21a0bef882343e6)  
[All search outcomes](s35-summary.csv) · [Coverage and sign errors](s35-errors.csv) · [Product errors](s35-products.csv)

## What varied

The synthetic pulse splits a fixed energy between two orthogonal carriers near 2.7 and 6.8 kHz. Its signed relative contrast z determines the two shares (1+z)/2 and (1−z)/2. Low absolute contrast makes the shares similar. It does not make the pulse quieter. One sign is positive when the lower band dominates, negative otherwise.

The planted case has a constant product of the signs in each non-overlapping triple. **F** uses a fixed absolute contrast .9/√3. **V** varies it uniformly from zero to .9. This matches the population second moment. Within each pair the pulse times and signs, phases, gain and receiver noise are shared. In the unstructured comparison the same magnitude schedules carry independent signs. The V triple case still has a discrete product rule even though its magnitudes vary continuously.

The Full interval is [2,10) seconds of the synthetic source. The four views share a draw, combining two receiver noise streams with two crop origins. H-G uses a frozen regression on WhAM block 10. HR-G uses shifted training targets and the H-G peaks. D-G uses the codec. P compares the two known energy bands directly. All processing here starts from the S34 tracks. No new model pass or fitted parameter was needed.

## Is the failure in the peaks or the signs?

The first letter of a crossed row chooses the peak list. The second chooses the signed scores at exactly those frame indices. The two crossed rows require both records. Low, Other and All keep V peaks and scores with the indicated true signs substituted at matched events. Extra peaks keep their own signs. Original FF and VV are the only single-record, unassisted rows here.

The fixed search tests all phases at lengths 2, 3 and 4 with at least six blocks, using the S34 conditional tail threshold 1/180. Timing means a length-three phase can match the true groups with F1 ≥ .90. Location requires the winning phase, length and majority orientation to agree with truth at that overlap. Detection also requires the threshold. The first three columns count draws succeeding on **all four** views. A false declaration on **any** view counts against a Random draw.

| H-G inputs | Timing /24 | Located /24 | Detected /24 | Detected views /96 | Random calls /24 |
|---|---:|---:|---:|---:|---:|
| FF | 24 | 23 | 22 | 93 | 2 |
| VV | 24 | 2 | 0 | 13 | 0 |
| VF | 24 | 23 | 20 | 91 | 1 |
| FV | 24 | 3 | 0 | 14 | 0 |
| Low | 24 | 24 | 24 | 96 | 0 |
| Other | 24 | 9 | 0 | 18 | 1 |
| All | 24 | 24 | 24 | 96 | 0 |

Supplying F signs on V peaks restored 20 joint detections. F peaks with V signs restored none. Of 96 VV views, **13** were hits. In **81**, a correctly oriented phase had sufficient overlap but no such phase passed the evidence threshold. In **2**, none of the feasible phases had the right orientation. None failed the timing test or lost to a competitor after a correct phase passed. These are ordered categories. A competing candidate can still win in a view where the correct phase never passes. The views are dependent.

## Sign and product errors

Match one to one within one native frame. Bin both records by the **V member's** absolute contrast. F is a paired reference with constant magnitude across all bins. In both panels H-G matched all 6,424 event observations per member. F and V had respectively 18 and 19 extra peaks among triples, and 19 each among random signs.

| V magnitude | Triple F | Triple V | Random F | Random V |
|---|---:|---:|---:|---:|
| [0, .30) | 45/2180 | 687/2180 (31.5%) | 43/2180 | 662/2180 |
| [.30, .60) | 48/2032 | 113/2032 (5.6%) | 51/2032 | 116/2032 |
| [.60, .90] | 51/2212 | 6/2212 (0.3%) | 50/2212 | 7/2212 |
| All | 144/6424 | 806/6424 | 144/6424 | 785/6424 |

Low-band errors increased in all 24 draws in each panel. They also occurred without the triple rule. This points to a limitation of the acoustic readout shared by the two cases.

All 2,072 true triple observations had consecutive matched peaks on VV for H-G. The numbers with zero, one, two and three sign errors were 1,393, 583, 90 and 6. Only odd counts reverse the product. The 589 reversed products fell to **107** when the 2,180 Low signs were revealed, or to **520** when the other 4,244 were revealed. Two wrong signs can cancel, so a single correction can also break a previously correct product.

For a label budget matched within each view, choose K out of M matched events uniformly without replacement, with K the Low count. For a triple with r errors, J of them are revealed with hypergeometric probability C(r,J) C(M−r,K−J) / C(M,K). Summing the probability of odd r−J gives **427.93** expected wrong products, compared with **107** observed for Low. Low beat this expectation in all 24 draws after summing the four views. This calculation covers product errors only. It gives no expected number of successful searches or independent significance test.

## Comparisons and reproducibility

| Readout | Triple VV sign errors | FF detections | VV detections | Low | Other | All |
|---|---:|---:|---:|---:|---:|---:|
| H-G | 806/6424 | 22 | 0 | 24 | 0 | 24 |
| HR-G | 2879/6424 | 0 | 0 | 0 | 0 | 24 |
| D-G | 1302/6422 | 0 | 0 | 0 | 1 | 22 |
| P | 5/6424 | 24 | 24 | 24 | 24 | 24 |

The low-band correction did not rescue the shifted-target or codec readouts. Direct power has prior knowledge of the bands and makes only five sign errors. The experiment cannot tell whether the information is absent in WhAM, obscured by the particular regression or lost when converting its output to a hard sign. A fresh challenge varying near-zero contrast mass independently of the rule and controlling the second moment would test the proposed mechanism. No cutoff or method was selected using this archive.

[s35_analysis.py](s35_analysis.py) checked S34 input hashes and reproduced all 1,536 original searches, including exact numerators. [s35_check.py](s35_check.py) and [s35_events_check.py](s35_events_check.py) reconstructed 103,068 peak observations, checked both sign sources, regenerated the correction lists and verified all 5,376 decisions and failure states with a separate integer counter. Small cases used exhaustive correction sets. Analysis and verification used 14.81 and 82.55 CPU seconds respectively. The seven new CSV files total 8,326,888 bytes. The local replay bundle includes source projections, the per-record tables and hashes. Run the checker with Python 3.10 and NumPy, with assertions enabled. No audio or model weights are needed for replay.

| Derived file | SHA-256 |
|---|---|
| s35-events.csv | `30fb084902a0456583bc7f8b008332146de99f4728c17360d5e8aabb0a419516` |
| s35-bands.csv | `3811beeed0a7f03a4336d1db6eb5a13475c699f8a7afff269295f02c886f4377` |
| s35-parity.csv | `162a58fa714b8c596473b6bd554d7c53f91e90e7751000b49d781c0f6c7891f8` |
| s35-results.csv | `cd43e7f56eb4ee7afd7c352a4a9a79c41d70dd94aa2086051a1f18b2ab6c4a55` |
| s35-summary.csv | `260c046664cdcacbb0c2b25fe7fa4e396a5d8f7feddfd3088fc6b64491db6974` |
| s35-errors.csv | `98a26dc2f8e6a532d39736976254f55bdc2151aad647240f680d5c4e8f14d77d` |
| s35-products.csv | `7be3e07f43b88986ad61a403947c42be6f56bb1c14f4907c58f7a56f679578f5` |

**Decision.** No new blind positive. The S34 stops and W2 data limitations remain in force. This analysis reuses an evaluated synthetic panel. No field audio or independent assessment material was used.
