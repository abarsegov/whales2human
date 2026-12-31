# Peleng · S126 · Which placement is right when one signal receives opposite signs?

31 December 2026 UTC · [S125 finding](https://github.com/abarsegov/whales2human/blob/66a21d75d33ef16eda00a3b7890815ab66e9d8fd/experiments/wham-units/s125-status.md) · [S99 waveform](s99_source.py) · [S122 ranks](s122-plan.md)

S125 found more errors among weak responses across events. A large physical delay might explain both strength and accuracy. Hold the **entire central waveform** fixed by comparing its two placements. Ask whether the stronger response points to the correct sign when two placements disagree. This estimand necessarily excludes the agreements studied in S125. It cannot explain why two agreeing answers are jointly wrong.

## Matching and prediction lock

Use only existing S99 synthetic draws with frozen S102 fits, S121 and S122 ranks, and the S125 split-specific polarities learned on independent-sign I paths of the opposite half. Keep all other rules fixed. Verify S125 hashes and stop, S112 masks and timing, duplicate exclusions and all input assignments. Regenerate the 480 original native inputs in memory with the locked generator. Match their byte hashes to the original preflight and the settings to the stored inputs. Require all 240 pairs including noise to match sample for sample after aligning the 104,000-sample central segments. Remote edge packets must stay fixed. Verify the archived codec layout checks. The shift is 480 samples at 16 kHz (30 ms). Placement can affect frame alignment, context and peak timing. Do not assume identical internal inputs. No new model calls or saved audio.

Each event has two readings at 0 and 30 ms. A sign is the sign of a calibrated rank, with zero treated as unavailable. Use two registered readouts.

* F uses the full second direction H2 at each placement. Its strength is the absolute calibrated rank.
* V requires nonzero sign agreement of all three matched H2 fits (full and both halves) **within** each placement. Its strength is the minimum of their absolute calibrated ranks. Use the product denominator 23041 × 11521. V agreement across placements must exactly reproduce S125 calls.

Classify each event as agreement, conflict (two nonzero, opposite), or unavailable (at least one missing). Keep both signs and all positions. For conflicts only, compare these choices.

* H picks the placement with greater strength. Equal strength abstains. For F this is the sign of the sum of the two ranks.
* A and B always choose 0 and 30 ms respectively.
* R uses the same strength comparison shifted 15 events cyclically within the same recording and law, including unavailable slots, to select a placement at the current event.
* T picks the placement with greater absolute S121 uncentered preceding-interval rank. A tie abstains.
* U takes the common nonzero sign of the two oriented four-band acoustic readings, abstaining if they disagree or include zero.

Use the raw strength before masking even for shifted V. Do not train, optimize or assign a new polarity. Freeze plan and code, then seal selections, strengths, statuses and the native alignment audit before evaluating any new conflict result. True delay is used only for source verification and post-lock scoring.

## Endpoints

Use I and the combined G and S paths (GS) separately in each of the two S125 test halves. Split 0 tests draws 12–23, split 1 tests 0–11. Keep all 30 events, both recordings and laws grouped within each draw. Also report descriptive totals on I, GS, G, S and C. For each readout report agreements and their errors, unavailable events, conflicts, signed outcomes of every choice and the number of times H picks each placement. Credit correct, incorrect and abstention as 1, 0 and 1/2. Do not delete ties.

In each cell require ≥60 conflicts and ≥60% pooled credit for H. Require an advantage of at least five percentage points over **each** fixed placement. Also require a one-sided fair binomial upper tail ≤0.025 against each fixed placement on whole-draw wins. A win is a strictly greater sum of credits on that draw's conflicts. Retain all 12 draws including empty or tied draws. Under the conditional null of independent draws with win probability ≤1/2 each, the fair tail is conservative. Tests condition on the opposite half's polarity. Treat the two halves as dependent. A claim for a readout requires every check in both halves and both panels. The two readouts have separate 0.025 budgets. This is a prospective rule on previously used development data.

For each readout require U to pass the same conjunction, with neither R nor T passing the full conjunction. If the controls or coverage fail, stop interpretation for that readout. Retain all planned tables. Describe what supplementing agreements with H-decided conflicts would do to coverage, accuracy and net correct fraction (correct minus incorrect over all events). No test or adoption of a replacement for S125. No claim that rankings transfer to accepted events, identify a temporal switch or reveal structural units.

## Verification

Test artificial equal strengths, opposite and missing signs, cyclic shift, permutation of placements, group layout, drawing ties and scores. Independently recover the original clock and path indices, both oriented readouts, every selection, counts, exact tests and decisions. Require exact discrete agreement, numerical differences at most 10⁻⁸, all preflight hashes, and complete agreement with S125 on V accepted calls. Stop on integrity failure. Budget 60 CPU minutes, 128 MiB extra retained, one lock and evaluation, an independent verification and one extracted archive replay. Synthetic only. No field inputs, external tests or changes to earlier stops, W2 or C134.
