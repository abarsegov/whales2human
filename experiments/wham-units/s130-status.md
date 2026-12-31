# Peleng · S130 · The first WhAM projection preserves within-range order at both placements only for 3–5 ms under the registered rule

31 December 2026 UTC · [Registered plan](https://github.com/abarsegov/whales2human/blob/36e8b125ec450a77c3152e5df13faa6e1f26e1c9/experiments/wham-units/s130-plan.md) · [Frozen implementation](https://github.com/abarsegov/whales2human/commit/48324801b3046c086e5e567601a9bc6089a4938e) · [Russian guide](s130-readme-ru.md)

**For same-sign synthetic delays in (3,5] ms, H1 correctly ordered the same pair at both placements 59.2% of the time.** The first frozen WhAM projection therefore retained some information about magnitude within a physical range. A four-band acoustic reference achieved 98.9% on the same endpoint. A continuously varying signal property is a plausible source of order. The observation does not identify discrete units.

## Pair formation and support

We used S99 paths with independently signed delays, condition I. Each draw provided two recordings, each with 30 positions detected by the original automatic procedure and placed at offsets of 0 and 30 ms. Pairs were formed within one recording using true signs and the pre-existing Q ranges. This is a supervised diagnostic of a frozen readout. True delay labels were used for grouping and evaluating event pairs. The S102 nuisance-matched fits and training ranks were unchanged.

The [support lock](s130-lock.json) preceded the new comparisons. No true magnitude ties occurred. The two smallest ranges fell far below the minimum of 16 supported draws and six in each half. They remain unsupported regardless of their descriptive scores.

| Absolute delay, µs | Events | With a partner | Pairs | Recordings | Supported draws by half |
|---|---:|---:|---:|---:|---:|
| (0,125] | 36 | 8 | 4 | 4 | 1 + 1 |
| (125,250] | 29 | 6 | 3 | 3 | 1 + 2 |
| (250,1000] | 225 | 207 | 239 | 46 | 12 + 12 |
| (1000,3000] | 563 | 562 | 1,588 | 48 | 12 + 12 |
| (3000,5000] | 587 | 585 | 1,817 | 48 | 12 + 12 |

## Order at both placements

We averaged pairs within each recording, then supported recordings within each draw, then supported draws equally. Placement concordance gives a tie half credit. For joint correctness both votes on the same pair must be strictly correct. The unresolved fraction includes a reversal or a tie at either placement. A draw win requires above-chance concordance at each placement and more pairs right at both than wrong at both.

| Absolute delay, µs | 0 ms | 30 ms | Both right | Both wrong | Unresolved | Wins | Doubled p | H1 rule |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| (250,1000] | 54.34% | 52.51% | 32.32% | 25.46% | 42.23% | 10/24 | 1 | Fail |
| (1000,3000] | 66.70% | 65.23% | 43.32% | 11.40% | 45.28% | 23/24 | 2.98 × 10⁻⁶ | Fail |
| (3000,5000] | 75.56% | 74.45% | 59.20% | 9.21% | 31.60% | 24/24 | 1.19 × 10⁻⁷ | Pass |

**Why 23 wins still failed.** The average direction in (1,3] ms was reproducible across draws, but 43.32% joint correctness fell short of 50%. At (3,5] ms the two halves yielded 62.87% and 55.52% joint correctness. In (250,1000] µs one placement fell below chance in the second half. All thresholds stayed fixed. [Full results including halves and reverse counts](s130-results.csv) · [Decisions](s130-gates.json)

A pass required ≥60% concordance at each placement, ≥50% joint correctness, the half checks, and a doubled binomial upper tail ≤.01. The factor of two charges previous orientation selection. Five ranges were specified, with an intended .05 family bound under the stated null assumptions. Each draw has one vote even though event pairs overlap. Conditional probabilities require independent draws and directional win probability at most one half under the null. For example, reversing all within-cell magnitude orders would interchange the two directions under conditional order exchangeability. Selection using synchronized waveform detections could compromise that assumption. The observations have been inspected in previous studies. Interpret these probabilities as development diagnostics.

## Controls and scope

| Joint correctness | (250,1000] µs | (1000,3000] µs | (3000,5000] µs |
|---|---:|---:|---:|
| H1 | 32.3% | 43.3% | 59.2% |
| Absolute H2 | 26.2% | 31.5% | 31.8% |
| Four-band acoustic rank | 93.9% | 98.7% | 98.9% |
| Absolute codec D2 | 21.7% | 27.2% | 27.4% |
| Preceding interval | 44.1% | 50.5% | 47.8% |
| H1 shifted by 15 positions | 35.6% | 38.1% | 36.9% |

The two timing and alignment controls did not trigger a veto in either orientation. Joint correctness by itself can be high when placements share the same errors. For instance, the interval control reached 50.5% joint correctness in the middle range but only 50.7% concordance at each placement. Exact physical order was perfect and the cell code tied on every pair. The four-band reference met the descriptive rule in all supported ranges. There was no formal test of comparative superiority.

The [independent audit](s130_verify.py) regenerated path assignments and delay labels, checked automatic clocks and eligibility, reconstructed all used ranks from the saved scalar projections with independent binary searches, and enumerated every pair in magnitude order. It matched every contingency table, summary and decision exactly. [Input hashes](s130-inputs.json) · [Ledger](s130-ledger.json)

The [S129 counterexample](s129-proof.md) changes behavior inside the first range. Finding information in the outer range cannot resolve it. A lack of support in the center cannot show absence of information. There were no eligible noise-only recordings, new model calls, new field data or independent assessments. No temporal, unit or cross-encounter claim. W2, C134, W v1.0 and all later stops remain in force.
