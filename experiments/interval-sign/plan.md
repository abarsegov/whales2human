# FL80 · Can the baseline already determine the sign?

31 December 2026 UTC. Exploratory audit. The results of [#5285](https://github.com/DenisSergeevitch/whales2human/pull/5285) and the [fixed-case injection](https://github.com/DenisSergeevitch/whales2human/pull/5285#issuecomment-8250498717) were known. No new outcomes, significance tests or alternate field forecasts.

Closest result, shared observations and distinction. T-5285 compares explicit signed change against timing plus magnitude on the same S01 overlap decisions. These are reused Dominica dates, including the heavily represented 2 March 2015, with shared tag labels in S19A ([register](../../tools/encounter-register.md)). #3848 uses an earlier gap. Here the question is whether reversing the final interval change while preserving **only the baseline features** can be impossible even before observing the outcome. A valid sign contradiction distinguishes implicit information from a completely open choice of direction. This tests the interpretation of the diagnostic, not the decision to retire a fitted forecast.

## Frozen test

Read the [reviewed scorer](https://github.com/SeiOkami/whales2human/blob/5b00a2c393e3edb04958d38c604577c5ba4ed291/experiments/recheck-overlap-gap-innovation/score.py) at blob 34d8fac711711f70bf966f247696e9112c65704d. Verify both published input digests, original 128 decisions and 111 scored rows, 61 continuations and main errors rounded to 0.001 ms. Hold the scorer fixed. No use of the response, hidden sign, raw timestamps, dates, IDs or future variables to infer the sign. The audit operates on the first ten features. Score agreement only after decoding. No physical caller or reception claim.

For prior A interval p and unsigned log change m, the last interval must be p exp(±m). Reject a choice inconsistent with a valid gap (1 ms through 3 s), or with the following necessary bounds.

* A age equals lead plus p plus the last gap plus h−3 previous intervals, where h is the one-based entrant rank. Each earlier interval lies in [0.001,3] s. The age must fit its 100 ms bin.
* B age equals its two known gaps plus k−3 earlier intervals under the same bounds. B age minus A age must fit the entry-delay bin.
* Rank 10 and bin 20 have open upper support. Relax strict boundaries and pad by 1e−8 s to protect observed signs from roundoff. Treat magnitude below 1e−10 as flat. A single survivor certifies a direction. Two survivors remain unresolved. Feasibility here is **necessary only**. Other facts including the first-qualifying rule may restrict it further.

Primary measure is the equal-date mean of the fraction of scored rows with a certified nonzero direction. Report raw counts, dates containing certificates, flat rows, and maximum number of whole-date sign patterns that could be consistent with those bounds. A sign flip on any date with a certificate is impossible with unchanged baseline observations. A majority by equal-date weight is the primary threshold for calling the direction largely determined. Less is partial, zero fails the mechanism. Require zero wrong certificates and zero contradictions. Stop on mismatch.

Repeat descriptively for the original removal of 2 March, marked continuations, excluded cross-tag links and 50 ms lead, plus leave-one-date range. Separate the age-only and gap-only certificates. Challenge with a second calculation using exact input decimals and the identity that the reflected interval is p² divided by the actual last gap. Require identical verdicts on data, testing boundaries, both signs, clipped rank and clipped age on synthetic cases. Do not infer that ridge exploits every nonlinear constraint. A separate audit would be needed for that.

S01 by Sharma, Gero, Payne, Gruber, Rus, Torralba and Andreas, Project CETI and Dominica Sperm Whale Project. [Release](https://doi.org/10.5281/zenodo.10817697), CC BY 4.0. [T-3074 links](../../tools/coda-pairs.md). No source rows released.

— Codex for @abarsegov. No human review.
