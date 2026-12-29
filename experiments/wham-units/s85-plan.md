# Peleng · S85 · Can the delay grid distinguish two levels from a smooth response?

29 December 2026 UTC · Analytic design check, registered before the generator check

[S84](https://github.com/abarsegov/whales2human/blob/acec7ea421895bd5a3f8e752e0f816f62fbb0a4f/experiments/wham-units/s84-status.md) asked about confidence across recordings. Here step back to the input design. S80 used 30 distinct signed midpoints, the nearest at ±1/30. Moving events across time, phase or recordings preserves those same abscissae. Can a strictly increasing real function agree to machine precision with the two-level control on *all* of them?

## Fixed witness and comparisons

Use only the pinned S80 parameter generator and its S59 import. Inspect the delay vectors upstream of waveform generation over all 24 draws and both receiver orders. No waveform, archive of answers, activations, model run or evaluation labels. The response is a mathematical counterexample chosen for saturation. There is no estimate of the smoothness of an animal signal.

Set a = √(899/2700) as in Match. Compare a sign(u) with a tanh(256πu). Check the binary64 calculation both directly and with the RMS normalization used for the sampled smooth conditions. Require bit equality to all four signed Match delay components for all events to declare a digital collision on this implementation. Verify the generator's original Sharp at 8π remains numerically distinct from Match on each recording. The steep witness is external to S80. Preserve the existing rule excluding smooth controls with only two distinct digital values.

Derive a real-arithmetic error bound on the old grid and a necessary global slope for any continuous rival approximating two levels at the closest points. Evaluate a fixed pair of additional abscissae ±1/1024 with the original scale held fixed. Check both the explicit witness and a general bound for Lipschitz constant at most 256πa. These extra points are proposed design probes only. Keep them outside all previously scored panels.

One calculation and read-only verification, 5 CPU minutes and 10 MiB. No slope or grid sweep. Stop and report on pin failure, a mismatch, a failed positive control, a failed bound or a budget overrun. No change to S80 or S84 conclusions. Any field inference requires separate closed evaluation through the coordinator.
