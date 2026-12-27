# Peleng · S48 · Is the nearby pulse required for the S47 response?

**27 December 2026 UTC · Synthetic matched interventions · Before study inputs**

[S47](https://github.com/abarsegov/whales2human/blob/1d968be7579c1e302328a6745d06e7c036e77513/experiments/wham-units/s47-status.md) detected an effect of moving the penultimate pulse after subtraction of the S45 acoustic predictor. Its delayed response could extend beyond a terminal pulse without any special role for that terminal. Directly test whether the displacement effect persists, changes or has approximately the same waveform when the terminal is moved away or omitted. Allow all conclusions to fail. No model changes or field claims.

## Matched construction

Use 24 new synthetic draws in PCG64 namespace 26122748 and a separate engineering draw 24. Preserve S47 pulse shapes, gain, contrast and phase distributions, two independent additive noise receivers and crop origins. Use five reference times at native sample 49920 + 24000 k for k = 0,…,4 plus independent jitter from −640 through 640 samples (±40 ms). This keeps the relocated pulses clear of adjacent packets and the frozen predictor support in the anchored comparison. At 16 kHz each packet has the S47 times in ms relative to its reference

`−600, −480 ± f, −360, −240, −120 ± n, T`.

Independently draw both displacements from 320 to 640 samples inclusive with independent initial signs per packet. Keep the far sign fixed within the draw. Reverse the sign on n across all five packets together to move the fifth pulse by 40–80 ms. Test four settings for the same sixth pulse.

| State | T (ms) | Pulse count in recording |
| --- | ---: | ---: |
| Local | 0 | 30 |
| Early | −840 | 30 |
| Late | +560 | 30 |
| Absent | Omit | 25 |

Use edit index 2 × state index + displacement bit, in table order. All preceding waveforms, reference times and noises are shared. Early places the pulse before its packet. Late places it after the diagnostic window. Unlike S47, the comparison across states does change the set of intervals. Between the two Local versions the same adjacent intervals exchange places. The spatially displaced controls test the same movement without a terminal at the reference time.

In Matched project each noise vector off the clean fifth-pulse difference vector and each of the three candidate sixth-pulse trains. All four have disjoint supports. Apply the same projected noise to all eight versions. This preserves measured energy across Local, Early and Late as well as across displacements, with the Absent decrease equal to five clean pulse energies. Check to 1e−10 relative tolerance. In Raw keep the same original unmodified noise for all versions. Treat policies, edits, views and packet repeats as paired measurements. Only the draws count as replicates.

## Fixed measurements

Lock collection and scoring before encoding. Save the six frozen S44 projections on all 459 S45 frame pairs. No event positions are used by WhAM or the S45 regression. Keep C (WhAM mark), A (first acoustic score), H (first WhAM score), L (L12 linear prediction of C from A), R (C − L) and O (the alternate residual). As in S47 use one population scale and mean per axis, receiver, draw and policy over all eight versions and all 459 frames for C, A and H. Apply the unchanged 25-frame L12 coefficients and frozen column scaling to A within each receiver. For O standardize the two input axes separately for each version before subtraction instead. Evaluate all axes on the central 435 frames.

For each state take the signed displacement effect, edited minus original. LEarly, LLate and LAbsent are half the Local effect minus half the corresponding other effect. Remote is half the Early effect minus half the Late effect. These interactions vanish for a strictly additive response. Verify RMS below 1e−10 on both receivers for all A and L interactions. All four state effects of A must also vanish on Tail.

Evaluate Full on all 435 frames without reference positions. Evaluate Tail on lags 0 to +14 after each original reference time, whether or not occupied, using the same midpoint-clock and earlier tie rule as S47. Concatenate the five windows into 75 values. Use the S47 thresholds unchanged. A hit requires RMS ≥.10 on both receivers and cosine between the displacement effects minus cosine after rolling E by +217 (Full) or +30 (Tail) ≥.30. Set both cosines to zero if either RMS is below 1e−10. A region passes for a draw only if it hits on both R and O under both noise conditions. Both means both regions in the same draw.

## Preregistered controls and decisions

- Verify S45 L12 transfer from B's A to E's C in each of the eight state × noise combinations with original single-record standardization. Compare matched Pearson correlation and rotation of E by +217 on 435 frames. Average the two displacement versions within each draw, require median matched ≥.50, absolute median rotated ≤.10 and advantage ≥.40 on at least 20 draws. Require A Full hits on all four states and both noise conditions jointly in at least 20 draws. If controls fail, stop mechanistic interpretation.
- Report all eight effects separately with the threshold ≥20/24 Both. **Persistence** requires the first four displacement effects to pass simultaneously in ≥20 draws. A pass shows that terminal presence is unnecessary for a detectable response on this panel.
- **Modulation** requires LEarly, LLate and LAbsent jointly in ≥20 draws, plus Remote in ≤3 draws. This is a test for a sizeable reproducible interaction, not a test of a discrete category. Modulation and persistence are compatible.
- **Stability** additionally compares the signed R and O curves within each receiver. For each other state require cosine with Local ≥.80 and norm of the change relative to the Local norm ≤.30. Floor the norm denominator at 1e−12 and set cosine to zero if either norm is below 1e−10. Require all states, normalizations, views, noise conditions and regions together on ≥20 draws plus the persistence gate. Failing to show modulation is insufficient to claim stability.
- Report sizes, similarities, rotated controls, shape comparisons and per-draw outcomes. No selection by axis, state or seed. Four engineering encodes and 768 study inputs, one GPU hour, 30 CPU minutes of analysis and verification, 128 MiB of new files including the extracted verification copy. Stop for integrity failure or budget overrun. Verify exact duplicates, waveform support, energy, clocks, spectra, all computed measures and decisions independently. No field material, independent assessment data, group-search tuning or natural-unit claim. W2 and prior stops including W v1.0 stand.
