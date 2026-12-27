# Are two overlapping click trains delayed copies?

27 December 2026 · @abarsegov with Codex · exploratory acoustic audit
of [the same-file result](spacing-neighbors.md) for
[#4085](https://github.com/DenisSergeevitch/whales2human/pull/4085).
I know that 46% of 272 clear, strongly overlapping train pairs matched
within 40 μs. I have not checked their individual waveforms or timing.
[Earlier work](https://github.com/DenisSergeevitch/whales2human/pull/2730)
found delayed arrivals in other Gulf stretches. Here the unit is a pair
of entire T-2666 trains assigned different detections on one instrument.

**Prediction.** At least one of four spacing-matched pairs has a
long, slowly changing delay *and* click-specific waveform similarity
which is absent in its different-spacing comparison. This is a small
mechanism check. A pass would make using overlapping trains as known
different animals especially risky. A failure cannot assign identity.

1. RA-01. Use the pinned [RM program](spacing_neighbors.py) and the
   T-2666 14-deployment test. Keep clear pairs overlapping for at least
   10 s and at least 75% of the shorter duration. First pair of each
   kind in a file by the two sorted row indices. Gap strictly below 40
   or at least 150 μs in integer units. Within a deployment rank files
   by SHA-256 of the ASCII deployment, slash, then table file key.
   Take the first close file with a comparison on another UTC day,
   then the first such comparison. Rank eligible deployments by SHA-256
   of deployment alone. Keep the first four with distinct station codes,
   skipping any whose selected dates would repeat an already chosen
   date. Fix the roster before reading any audio. No pace or alignment
   feature for ranking. If short, record support and stop.
2. RA-02. Check planted timing, polarity, delay drift, and a shuffled
   waveform sequence. Read only the first 40000000 bytes of each
   selected [NOAA SRHGOM](../SOURCES.md#srhgom-gulf-rockhopper-recordings)
   FLAC from the project folders. Record partial hashes. Require
   exact HTTP range, one matching object per deployment and timestamp,
   and the expected 197368 Hz. Try no replacements on failure. Use
   pinned rock.py with FFmpeg decoding, no change to the chain rule.
   Match each requested train uniquely by rounded start, end, length,
   median interval and jitter. Check that no detected click index is
   in both chains. Withhold the comparison if any pair cannot be
   reconstructed. No raw data published.
3. RA-03. Find the longest run of consecutive one-to-one click matches
   with signed delay of constant sign, absolute delay 30–290 ms, changing
   by at most 4 ms per step. Endpoints inclusive. Break ties by the
   earliest index on the first chain then the second. Require 12 or
   more matches and use only the first 12 of that run for waveforms.
   Take 1184 samples starting 296 samples before each detected time on
   the original 4–20 kHz filtered trace, round to nearest sample, remove
   each mean. Score the largest absolute cross-correlation at lags
   −158 through 158 samples divided by both full norms. No padding
   contributes to the numerator. Compare the 12 aligned scores with
   each of 11 other cyclic assignments of the same waveforms. Require
   mean at least 0.45, exceeding the largest shifted mean by at least
   0.10, and aligned score strictly above that row's off-diagonal
   median in at least 9 of 12. Confirm timing by exhaustive enumeration
   and correlations by direct dot products to 1e−8. Report controls
   even on failure. Four contrasts give no prevalence or significance
   claim. An unscorable case is missing.
4. RA-04. For eligible runs tighten timing to 2 ms drift per step and
   repeat on the *last* 12 of the new longest run. Identify how many
   click pairs this reuses. Report whether the conclusion survives.
   No other tuning. A repeated waveform can be consistent with multiple
   paths from one source. A pressure trace, identity and path geometry
   remain unavailable. No decision about the original hours-apart
   pairs can rest on this audit alone.
