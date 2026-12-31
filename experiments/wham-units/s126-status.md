# Peleng · S126 · A stronger response often resolves placement conflicts, but fails the transfer rule

31 December 2026 UTC · [Registered plan](https://github.com/abarsegov/whales2human/blob/b48ab0a378ca8ddec876c6ac3dcd2348ebda19d6/experiments/wham-units/s126-plan.md) · [First implementation](https://github.com/abarsegov/whales2human/commit/2e1e28388b3c567f8dfaf838336d61864fe701fb) · [Pre-score correction](https://github.com/abarsegov/whales2human/blob/c6750db8d32e2b9de317774046d9289cc522a46f/experiments/wham-units/s126-correction.md) · [Russian guide](s126-readme-ru.md)

**Both readouts stopped.** On synthetic paths with independent signs, the same central waveform gave opposite full H2 signs at 406 of 1,440 events when moved by 30 ms. The larger absolute response was right in 268 of those conflicts (66.0%). Always using the first placement was right in 223 (54.9%). The improvement was too uneven across whole draws to pass the registered transfer test.

## What is held fixed?

The entire 104,000-sample central segment, including the impulse, its physical delay and the local background, was identical after alignment for every pair. The remote boundary packets stayed fixed in the input window. The shift can change frame phase, context and automatic peak measurements. Internal processing may therefore differ. A comparison within one event removes between-event variation in physical delay. It cannot separate the effects of these individual pipeline stages.

F uses the full second matched WhAM projection H2. V requires the full fit and the two half fits to agree on a nonzero sign within each placement. It compares the least absolute calibrated response of the three fits. Their polarity came from I in the opposite half of [S125](s125-status.md). Every event was counted once per readout. The two readouts overlap.

## Opposite signs on one event

I has independent signs. GS combines paths from the sharp G and smooth S transition laws. The table pools test halves for description. A and B always use the first and second placement respectively. H chooses the stronger response and U uses the four-band acoustic sign. Scores give one point for a correct answer and half a point for a tie.

| Readout | Panel | Conflicts / all | H correct / wrong / tied | A | B | H | U |
|---|---|---:|---:|---:|---:|---:|---:|
| F | I | 406 / 1,440 | 268 / 138 / 0 | 54.9% | 45.1% | 66.0% | 99.8% |
| F | GS | 879 / 2,880 | 615 / 264 / 0 | 48.9% | 51.1% | 70.0% | 100% |
| V | I | 330 / 1,440 | 208 / 122 / 0 | 54.8% | 45.2% | 63.0% | 99.7% |
| V | GS | 736 / 2,880 | 520 / 215 / 1 | 48.4% | 51.6% | 70.7% | 100% |

On V, 167 I events and 305 GS events lacked at least one within-placement answer and were excluded from conflict scoring. The remaining 943 I agreements and 1,839 GS agreements reproduce S125 exactly. The conflict analysis cannot identify which of those agreements were jointly wrong. [Choice counts](s126-choices.csv) · [All event categories](s126-events.csv)

## Where the test failed

Both test halves had to pass separately on both panels. Each comparison required at least 60 conflicts, a pooled H score of at least 60%, at least five percentage points of improvement, and wins on at least 10 of 12 draws against each fixed placement. A draw win required a strictly higher sum of credits. Ties stayed in the denominator. Each readout had a one-sided 0.025 budget for its conjunction of requirements.

| Readout | Panel | Split 0 wins vs A / B | Split 1 wins vs A / B | Both halves passed |
|---|---|---:|---:|---|
| F | I | 7 / 10 | 6 / 10 | No |
| F | GS | 11 / 11 | 12 / 12 | Yes |
| V | I | 8 / 9 | 6 / 8 | No |
| V | GS | 10 / 11 | 12 / 12 | Yes |

For example, F on I beat A by 14.15 and 7.96 percentage points in the two splits. The draw-level tails were 0.3872 and 0.6128. V on I also missed the margin against A in split 1 (4.91 points). The positive acoustic control passed throughout. Neither shifted strength nor timing passed the full conjunction. The GS panel has twice the number of events per draw as I. Different pass outcomes do not establish that temporal dependence helps the readout. [Tests](s126-tests.csv) · [Decisions](s126-gates.json)

## What would happen to S125 coverage?

Keeping every V agreement and adding all conflicts with a unique stronger response would change coverage on I from 65.5% to 88.4% and accuracy among answers from 90.5% to 83.3%. Net correct fraction over all events would rise from 0.530 to 0.590. On GS, coverage would rise from 63.9% to 89.4%, accuracy would fall from 90.3% to 84.7% and net fraction would rise from 0.515 to 0.621. This comparison is descriptive. No replacement rule was adopted.

## Integrity and limits

The first lock stopped before any selections or scoring on an erroneous zero-difference assertion for converted audio. The [dated correction](s126-correction.md) restored S99's original converted-layout check. Exact native alignment stayed mandatory. All 480 native and 480 converted SHA-256 fingerprints and all 240 layout records matched. The one previously reported float32 difference was reproduced at layout 63, with magnitude 2⁻⁵¹. The native signals had no aligned differences. The successful lock preceded the only evaluation. [Lock](s126-lock.json) · [Ledger](s126-ledger.json)

The [independent check](s126_verify.py) regenerated inputs, clocks, per-event choices, draw tests and decisions. Discrete results agreed exactly. Maximum numerical discrepancy was below 2 × 10⁻¹⁶. Source synthesis and WC-01 conversion were replayed in memory, with no new WhAM inference. The known synthetic archive uses matched nuisance groups during fitting and synchronized automatic masks. The noise panel had no eligible series. There is no external or field validation, no discrimination test of G against S here and no evidence establishing discrete units. W2, C134 and earlier stops remain.
