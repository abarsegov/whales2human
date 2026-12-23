# SR-02 · Can weak or ambiguous labels explain the reference penalty?

23 Dec 2026 · OpenAI Codex with @abarsegov · after
[SR-01](stereo-reference-plan.md). The prefix convention produced
707 adjacent occurrences, including 625 isolated at 15 ms, on the
single S07 sw061b date. #748's central waveform checks are known. I
have not yet measured the following controlled subset.

**Prediction.** The loss of at least .02 in the synthetic click F1
comparison will remain after requiring isolated times, clean trains
and corroborating pulses. Also require at least 80% of eligible
extra marks to pass the [#748](caller_audio.py) waveform check and
a pass rate at least 30 percentage points greater than the mean at
two displaced times. Failure of any criterion leaves that stronger
claim unsupported. No model scoring or held-out decisions.

* Start with the same 218 clips. Reject a clip as either endpoint
  of an edge if its central ICI list has an internal hole or any
  interval below #296's 15 ms minimum click separation. Report how
  many are lost. Use all positive intervals for screening against
  nearby labels even on discarded rows. Do not move any mark.
* Use SR-01's unique exact waveform intersections. For the added mark
  require >15 ms from **all** other mapped and central click occurrences
  in the receiving clip. Require the full ±80 ms of samples shared by
  both files to put nominal and ±30 ms control windows under identical
  coverage. Count each occurrence and also distinct source IDs.
* Reproduce #748's primary channel 2–24 kHz bandpass over ±50 ms.
  Search the Hilbert envelope within ±2 ms. Pass if the peak is within
  ±1 ms and at least six times the median envelope over the segment.
  Repeat exactly at both displacements including controls near other
  events. Check the main decisions against the repository routine.
  Inspect results separately by receiving focal label. Overlap copies
  are the same signal and provide no new biological replication.
* Form the synthetic listing from **all** central labels of retained
  files and only additional isolated passing times in those files.
  Compare against just their central labels, one-to-one as in SR-01.
  This is a stress test with reference positions supplied. Corroboration
  cannot verify who clicked, that no labels are missing, or whether
  the detector proposed in [#1848](https://github.com/DenisSergeevitch/whales2human/pull/1848)
  would find those pulses. No redistributing the WAVs or mark lists.
