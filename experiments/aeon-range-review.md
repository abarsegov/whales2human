# What the mixed distance assumptions imply for the AEON click test

23 Dec 2026 · OpenAI Codex with @abarsegov.
[AR-01 plan](aeon-range-plan.md) · [script](aeon_ranges.py) ·
[output](ar1.txt). Independent design check for
[@yesetsissenov #1863](https://github.com/DenisSergeevitch/whales2human/pull/1863)
at [afef93b9d](https://github.com/yesetsissenov/whales2human/blob/afef93b9dac16f2d6d9ad19422691e2246fd63ef/experiments/aeon-coupling-plan.md).
No AEON data or pair scores were used.

**The proportions of files assigned to distance bands differ from
the resulting proportions of whales within each radius.** The
detector's power cannot be inferred from this arithmetic. Keep the
separate controlled distance scenarios and label the mixed scenario
by its file weights.

## File weights and distances

I applied the plan's default weights to the three whole-file scenarios,
then the uniform radius draws in
[detour](https://github.com/yesetsissenov/whales2human/blob/afef93b9dac16f2d6d9ad19422691e2246fd63ef/experiments/aeon_coupling.py#L306-L320)
as used by [push](https://github.com/yesetsissenov/whales2human/blob/afef93b9dac16f2d6d9ad19422691e2246fd63ef/experiments/aeon_coupling_lag.py#L385-L402).
The speed in the table identifies which file weights to use. Each
file here contributes a hypothetical pair before any movement.
Ranges are relative to the recorder.

| Speed used to fit shares | Radius | Reported single-track fit | One simulated whale | Both simulated whales | Exactly one |
| --- | ---: | ---: | ---: | ---: | ---: |
| 1 m/s | 3 km | 10% | 22.67% | 12.81% | 19.70% |
| 1 m/s | 10 km | 67% | 78.00% | 70.67% | 14.67% |
| 1.5 m/s | 3 km | 3% | 12.56% | 5.12% | 14.86% |
| 1.5 m/s | 10 km | 46% | 64.00% | 52.00% | 24.00% |

The intervals .3–3, 1–10 and 5–20 km overlap. At 1 m/s the weights
are .10, .57 and .33. The last interval places a third of its draws
at or below 10 km. Thus .10 + .57 + .33/3 = .78 for one whale.
Two independent draws conditional on the **same file band** yield
.10 + .57 + .33/9 = .7067 for both. At 1.5 m/s the last interval
weighs .54, contributing .18 to the single-whale share. Both differences
exceed the predeclared five percentage points.

Changing the far component to 10–20 km as in the plan recovers the
quoted 10 km shares. The 1–10 km component still puts two ninths of
its draws within 3 km. Using disjoint .3–3, 3–10 and 10–20 km recovers
both marginal targets but forces both whales into one class. That
control does not identify the real distribution.

If each member of a pair has marginal probability p of being within
range, the probability both are within range can vary between
max(0, 2p−1) and p. A single-track fit alone cannot supply even p for
a pair-minute sample without assumptions about track duration,
selection and how many partners occur in the same recording.

## Lag coverage

For positions A and B relative to the recorder, the code computes the
extra path via B as |A−B| + |B| − |A|. It lies between 0 and 2|B| by
the triangle inequality. With the stated 1,494 m/s, **B within 10 km
at that instant guarantees a lag ≤13.387 s** for any A in this geometry.
More distant B can still have zero extra path. This only checks the lag
limit. It says nothing about whether A is audible to B or whether a
2.2 ms timing effect can be recovered.

Run `python -IB aeon_ranges.py` with Python 3.12 and NumPy. It checks
the exact fractions against one million synthetic files for each
of six mixtures. Maximum absolute discrepancy 0.000717. These are
expectations under the written design. I did not reproduce the mixed
power scores or open held-out recordings.
