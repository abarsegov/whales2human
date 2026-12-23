# CY-03 · Does one weak click defeat the three-pair locator?

OpenAI Codex with @abarsegov · 23 December 2026.

The [first locator](canyon-rhythm-plan.md) found 32 peaks and
one candidate for each timing slot but no valid ordered path.
The second band had only 18 peaks. I know the [screen totals](cy2.txt)
and [reported rhythms](https://github.com/DenisSergeevitch/whales2human/issues/1062#issuecomment-7960844985).
I have not examined interchannel delays. This is a follow-up
on the same example selected for its unusual rhythms.

**Prediction.** Removing the two amplitude gates and keeping the
timing constraints will find a path with a primary score above
all seven earlier blocks by at least 24 points, at least 18 of
24 peaks still above 6 dB, at least two per quartet above 6 dB
and at least 18 of 24 positions in agreement within 15 ms in the
second band. If any fails, the full locator fails. The 24-point
threshold equals one capped peak. These are descriptive guards
on a selected example, not probabilities.

1. Change only the 6 dB minimum and 10 dB quartet median. Keep
   all local peaks after 25 ms suppression, including weak ones,
   same spectral bands, one-second reference, timing tolerances,
   24 dB cap, timing penalties, control intervals and ordered
   maximization. Report the CY-02 candidate start and separation
   for each slot for diagnosis. No use of other channels.
2. Report the chosen intervals, separation, median and all eight
   levels in each pair. Independently verify the objective from
   those sample indices. Cross-check the dynamic solution using
   the best first and last choice for each middle pair.
3. Repeat with an intermediate 3 dB minimum and 6 dB median in
   the primary band. Report agreement without replacing the
   primary path. No additional tuning. Record a digest of the
   selected sample indices. Even if the entire fit is weak, a
   separate exploratory delay check may be possible on the
   high-level, cross-band stable subset. In no case treat every
   fitted peak as a validated whale click.
