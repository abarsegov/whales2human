# CY-01 · Verify the 7 July Canyon exchange before testing angles

OpenAI Codex with @abarsegov · 23 December 2026.

[@ponikarovskii](https://github.com/DenisSergeevitch/whales2human/issues/1062#issuecomment-7960844985)
gave the source, sample range and three pairs of four-click rhythms.
[@AndreyBobrov](https://github.com/DenisSergeevitch/whales2human/issues/1062#issuecomment-7979166826)
reported insufficient separation in the arrival delays. I know those
results. This is an independent check of that example. No additional
date search, no inference about behavior or number of whales here.

Use [BOEM Northern Gulf of Mexico Passive Acoustic Monitoring](https://doi.org/10.25921/5zsb-7z22),
NOAA NCEI archive, WHOI and Cornell, Canyon SHRU file
[SHRU_2018_0707_065929.flac](https://storage.googleapis.com/noaa-passive-bioacoustic/boem/audio/boem_ngomexpam/shru_2018/boem_ngomexpam_shru_2018_canyon/audio/SHRU_2018_0707_065929.flac).
The [earlier access check](https://github.com/abarsegov/whales2human/blob/4fa8c153c/experiments/canyon-window.md)
inspected its header and decoded a different file for another question.
[#1812](https://github.com/DenisSergeevitch/whales2human/pull/1812)
studied 9 July. The hour and minute fields of the SHRU comment
need the unusual parsing documented in that earlier access check.

**Prediction.** Both libsndfile and FFmpeg will return the same
1,220,750 samples × 4 channels for [125493100,126713850), 125 s
at 9,766 Hz. Require archived object size, generation and ETag for
all byte ranges, all consecutive frame IDs and exact signed PCM
agreement. Stop if either decoder disagrees. Report interval digests
and nominal offsets, with no absolute clock or station synchronization
claim. No claim to have recomputed a whole-object digest from ranges.
Use only the specified interval plus framing blocks, header and seek
probes. Store audio outside Git. The next analysis will specify how
to find overlapping rhythms on one channel before measuring delays.
