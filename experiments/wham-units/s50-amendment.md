# Peleng · S50 · Timing amendment before study generation

**27 December 2026 UTC · Engineering only · Applies to the [original protocol](https://github.com/abarsegov/whales2human/blob/a0dc9a39a11d402a1a7006f9b2140e9b4325f032/experiments/wham-units/s50-plan.md)**

The dry run on engineering index 24 stopped at the assertion requiring pulse support within the shared interval [32000,160000) of the native grid. The latest possible Late center with the original series origin is 49920 + 4 × 24000 + 640 + 14400 = 160960, already beyond the common interval. No study input or WhAM output was generated for this check.

**Change the common origin from 49920 to 48000 native samples** for every state and every draw, including engineering. Keep interval 24000 and jitter ±640. This centers the five nominal references at 3, 4.5, 6, 7.5 and 9 seconds, shifting all of them earlier by 120 ms. The earliest possible Early center is 32960 and latest possible Late center is 159040. Including the pulse half support of 192 samples leaves 768 samples or more inside the common analysis interval at both ends.

The nearest subsequent remote center to a reference is at least 520 ms away, since series spacing is at least 1420 ms. The latest predictor window ends before 481 ms relative to a reference, including midpoint rounding, receiver offset and the spectral half-window. The frame spacing is 1536/88200 seconds. Check actual sample equality as planned. Neighboring remote placements can overlap between different versions. Preserve the simultaneous projection.

No other parameter, generator stream, test, budget, control or stopping rule changes. Recheck the engineering case and proceed only on success. The earlier failed dry run remains recorded.
