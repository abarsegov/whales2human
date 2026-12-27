# Peleng · S52 · Can distant context modify an identical codec displacement?

**27 December 2026 UTC · Synthetic only · Locked before study inputs**

[S51](https://github.com/abarsegov/whales2human/blob/55ef32fa56bd06a947f934866f57987dd6251166/experiments/wham-units/s51-status.md) matched the local waveform at the input to the codec. Vectors delivered to the coarse model still differed near close predecessors. A retrospective input geometry check on the 459 archived S51 frame pairs found 2,368 frame comparisons where both the displacement and Local versus Solo changed the input vector, with none for Early or Late versus Solo. S52 uses fresh scenes, checks all 575 vectors and explicitly crosses inside and outside vectors for Local and Solo. No supplied category inventory and no natural-unit claim.

## Inputs and calibration

Keep [S51](s51-plan.md) geometry, physical checks, adapter, corrected context pulses, anchor at 1.5 s, phase rules, receiver noise, crop shift and normalization. Draw 24 fresh scenes in PCG64 namespace 26122752, with index 24 reserved for engineering. For each scene and noise policy (Matched and Raw), use two independent receiver backgrounds B and E and all eight versions in the order Local, Early, Late, Solo, each with original and displaced fifth waveforms. Identical signed movement within scene. As in S51 require both absolute and relative float32 input differences ≤1e−9 on the five −190 through −50 ms windows for each context versus Solo at fixed receiver, noise and edit. Check peak, energy, fingerprints at the codec call and exact input uniqueness.

Let U denote the sequence of 575 exact 32-dimensional float32 vectors passed into the frozen coarse model from the codec. Compute all masks in each actual receiver clock, separately within scene and noise policy. Frame j on receiver v has center

`(16000 − 7000 v) × 88200 + (2j + 1) × 768 × 16000`

in ticks of 1/88200 of a native 16 kHz sample. Retain 459 paired frames for the reported response as in S51. Use fixed block 10 and fixed S44 projection C throughout. No layer, scale, seed, fit or threshold search.

## Natural check for context beyond the codec

At each of 575 frames, compare exact vector bytes. For each state X versus Solo identify the following sets.

- Movement frames where the vector changes between the two edits for either state.
- Context frames where X differs from Solo for either edit.
- Frames where these two sets intersect.

The fixed Wide region is the union of −320 through +300 ms inclusive around the five references. This contains the S51 movement range, with margin. For the primary interpretation require **all** Early and Late comparisons to have movement frames only inside Wide, no context differences inside Wide and zero intersections. Require both types of change to be present. Test on all frames, both receivers, policies, edits and scenes. If this fails, withhold the affected mechanistic conclusion without dropping exceptions.

Under this condition, either remote state and Solo are an exact factorial crossing at the coarse input. Swapping their inside or outside vectors reproduces a natural input byte for byte. Verify this identity. Both versions deliver exactly the same local displacement, and context outside is fixed across edits. A nonzero difference of displacement responses on a common linear scale must then arise after this input. A framewise linear acoustic control must have zero interaction. A reproducible difference may be small and continuous.

## Interventions for nearby predecessors

Use two masks. Core starts with the five −190 to −50 ms windows. Wide starts with the fixed region above. Add to **both** masks the union of all movement frames in Local and Solo. Include interval endpoints and use the same mask for both edits. This prevents any effect of the displacement from entering through changed exterior inputs.

- **Inside** takes Local vectors within the mask and Solo vectors elsewhere.
- **Outside** takes Solo within the mask and Local elsewhere.

Replace whole vectors without interpolation. Compare both edits as a two-item batch in original order. Verify the actual rows passed into the coarse model by storing hashes, including all padding frames, for independent reconstruction of every hybrid. Preserve positions, frozen parameters and default model path. In each scene, receiver and policy replay the original Solo pair through the direct coarse path and require matching block-10 readout to within 1e−8. Check repeated model output under different batch neighbors in the engineering test. Do not treat artificial hybrids as natural inputs. Seams can alter the response. Require both masks and both inside donors for the secondary exterior conclusion, and give the unmodified remote comparison priority.

## Measurements

For each natural version or hybrid take the edited-minus-original C curve divided by the **same** population standard deviation of C over the eight natural versions and 459 frames within scene, receiver and policy. Call the results D_Local, D_Early, D_Late, D_Solo and for each mask A (Inside) and B (Outside). No recording-specific z-scoring or acoustic subtraction enters these factorial contrasts. For the actual natural stimuli, verify the first spectral component and the S45 L12 predictor produce zero displacement contrasts under common scaling (RMS <1e−10). Keep the S51 A Full control and S45 transfer check.

| Outcome | Definition |
| --- | --- |
| Local, Early, Late, Solo | The four displacement curves |
| LocalGap, EarlyGap, LateGap | (D_X − D_Solo)/2 for the named X |
| Remote | (D_Early − D_Late)/2 |
| In, for each mask | (A − D_Solo)/2 |
| Out | (B − D_Solo)/2 |
| WithIn | (D_Local − A)/2 |
| WithOut | (D_Local − B)/2 |
| Cross | (D_Local − A − B + D_Solo)/4 |

Out and WithIn measure the change from replacing only the exterior, with Solo and Local interiors respectively. In and WithOut do the reverse. Check both additive paths to LocalGap and the identity twice Cross = WithIn − Out = WithOut − In.

Full uses the 435 central frames. Tail uses the 75 samples from five 15-frame windows starting at the closest midpoint to each reference, ties earlier. Keep the known displacement signs. The hybrid masks and Tail use experimental coordinates. This is not blind localization.

## Registered decisions and stopping

Report two separate properties for every outcome. Count only the same scenes passing both noise policies and both regions. Every positive decision requires ≥20/24 independent scenes.

1. **Aligned** tests scene-specific reproducibility independently of effect size. Require both RMS ≥1e−10, cosine similarity of B and E exceeding cosine after rotating E by +217 frames on Full or +30 on Tail by at least .30, and matched cosine strictly greater than that of the same B with each of the other 23 E scenes under the same policy, outcome and region. A cosine is zero when either RMS is below 1e−10. Count the same result for the natural D curves as a positive control. Do not interpret this ranking as a p-value.
2. **Large** keeps the previous size and rotation rule on the common C scale. Require RMS ≥.10 at both receivers and cosine advantage ≥.30 over rotation. This does not require the other-scene ranking. Report RMS relative to D_Solo as well (denominator floored at 1e−12). The contrast definitions already contain the factor 1/2. Do not call an aligned effect large unless it passes both rules.
3. **Primary remote context** requires EarlyGap and LateGap simultaneously aligned, plus the exact natural crossing above. Report large and joint counts separately. A failure of the geometric control prevents mechanistic attribution. Remote remains a descriptive check of placement dependence.
4. **Secondary exterior** requires both Out and WithIn aligned under both masks on the same scenes. Interior and Cross are diagnostics. Require simultaneous positive-control alignment of the four natural displacements in ≥20 scenes and all S51 acoustic controls for mechanism claims. No selection by region or normalization. S51's stopped claim cannot be reopened by a C-only result here.

Seal implementation before embedding and traces before scoring. Four engineering encodes and 768 distinct study inputs, 768 hybrid coarse evaluations plus 192 direct natural Solo replays, counted as individual examples. One GPU hour, 30 CPU minutes for analysis and checking, 160 MiB of new files including the archive and extracted verification copy. Stop on integrity or budget failure. Verify native reconstruction, input level, frame identity, clocks, hybrid masks and hashes, all outcomes and decisions independently. W2 and prior stops including W v1.0 remain. No field recordings or independent assessment material. A closed evaluation through the coordinator is required before field inference.
