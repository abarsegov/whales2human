# Does switching survive an own-rhythm control?

RPH-01 to 03 · 27 December 2026 UTC · @abarsegov with OpenAI Codex

Prior exposure includes the [role mixture](role-mixture.md), [occupancy](occupied-voice.md) and grouped forecasts on the same 221 [T-3803](https://github.com/DenisSergeevitch/whales2human/pull/3803) blocks. We know 1,278 switches on 2,667 edges and that independent periodic sources defeat the occupancy rule. [T-1324](https://github.com/DenisSergeevitch/whales2human/pull/1324) constrained switches to study gaps. Our earlier [overlap audit](https://github.com/abarsegov/whales2human/tree/codex/overlap-offset/experiments) concerned adjacent overlap reversals after [#3483](https://github.com/DenisSergeevitch/whales2human/pull/3483) on other tags. Here every observed onset interval **within each role** remains fixed. The current phase comparisons have not been scored. No confirmed outside caller, field confirmation or new prediction of behavior.

## RPH-01 · Conditional shifts

Keep the 14 single-view S19A dates, all blocks, durations and resets of RMX and OCV. On each block keep all wearer starts fixed and add the same integer number of milliseconds to all outside starts. No wrapping or deleting. End times move with starts. This keeps fractional millisecond residues as observed. Condition independently per block. A single-role block contributes its original zero switches with weight one. For mixed blocks first enumerate three nested sets.

- C, connected. No simultaneous starts, all consecutive gaps at most 10 s. Search all possible displacements, bounded by the opposite extreme starts plus 10 s. Ignore crossings of neighboring blocks outside this mathematical exercise.
- S, span. Within C keep floor((last onset − first onset)/2 s) equal to its original integer. Preserve the opportunity for both streams to be active at roughly the same time.
- M, matched (primary). Within S also keep exactly the observed number of intersecting cross-role series pairs, counting all pairs, not only neighbors. Use half-open series intervals with the stated durations.

Every admitted offset gets equal weight, including zero. Count consecutive switches after merging. Report mixed blocks, blocks with more than one switch total possible, admissible counts and observed and expected totals under each rule. Convolve integer histograms to get the exact inclusive upper fraction. Confirm zero shift, counts and switch sums on all M blocks with a separate implementation. Check small cases by brute force.

## RPH-02 · Pressure on the conclusion

Primary hypothesis is extra switching even at matched coactivity. Require all of (i) at least 1 additional switch per 100 original edges in aggregate, (ii) upper fraction ≤0.025, (iii) strictly positive residuals in all four RMX groups A, UF, S, J, (iv) at least 20 mixed blocks with variable switch totals across at least six dates. Include 103a only in the full count, never as an independent identified group. No adjustment of the frame to improve a score.

Require a positive residual and upper fraction ≤0.025 under each further challenge. Drop 061b, the largest date. Separately restrict M to offsets with both first and last credits unchanged. Separately couple offsets within date by using one uniform rank u per date and drawing the offset of index floor(u × number admitted) in increasing order for each block, independent between dates. Integrate over u exactly. Report loss of support and rank sensitivity. Count variable blocks again for the endpoint check. If fewer than 20 on six dates, withhold robustness. No other windows selected. These are conditional reference fractions on reused data, not evidence of independent encounters.

## RPH-03 · Controls and stopping

Test the periodic counterexample from OCV (twelve starts per voice, period 4 s, duration 1 s, independent phases on the two offset 40-point grids, all 1,600 phase pairs). Report the fraction with a matched one-block upper fraction ≤0.025 including forced cases. Check an irregular positive example using random.Random(3803465), 16 blocks, 25 wearer starts from zero with 24 successive randint(20,80)/10 s gaps. Put an outside start at the midpoint of each gap indexed 3 through 20 inclusive, zero based. Both roles have 0.4 s durations. Test whether M registers higher switching at the planned pooled 0.025 and one-per-100 thresholds. A failed positive control limits sensitivity. No tuning on either. Keep exact tie exclusions. Stop after controls and verification. No claim of generative independence for a conditioned phase and no new PR.

S19A from the Dominica Sperm Whale Project, retagged by Maor Assayag, Shane Gero, Orr Paradise and Roee Diamant. Distribute code and aggregates only.
