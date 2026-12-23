# CM-03 · Can any placement of the forecast clock separate the explanations?

23 December 2026 · @abarsegov with OpenAI Codex. Exploratory support
check on [CM-02](may-click-pause-plan.md) and
[@ZabelinK's #879](https://github.com/DenisSergeevitch/whales2human/pull/879).
Same sources and limits. At the original phase and gap g = 608,928 µs
the two recent flags disagreed in eight of 3,466 windows and in zero
of the 166 immediate returns. We have not counted other phases.

**Prediction.** No phase of the 300 ms schedule has ten discordant
target returns including at least two per day. A single phase meeting
both conditions refutes this prediction. This uses CM-02's support
screen. It is not a power calculation. No new regression or model
selection.

* Keep all 174 May anchors and the same cutoff limits from E+.3 through
  E+29.4 inclusive, always strictly before the next wearer start T.
  Keep the original immediate target C < T ≤ C+.3. For the 60 kHz
  sample clock test each integer shift 0 through 17,999 samples from
  E+.3, repeating every 18,000 samples within the limits. No assumption
  that every phase has the same targets near the edges.
* A pair whose first two pulses occur at a and b qualifies on cutoffs
  from b+1 sample through a+60,000 samples inclusive. Unite the intervals
  within each definition. Q uses the annotated first two clicks. R uses
  exactly CM-02's pooled outside pause rule. Count both kinds of
  disagreement and distinct anchors affected. Require the phase-zero
  counts to reproduce CM-02. Independently check the hit counts by
  evaluating the two original definitions at cutoff times.
* Bound the number of distinct returns even if **each** anchor could
  take its own best phase. Also check the full CM-02 range of
  whole-microsecond g values by partitioning it at each adjacent gap.
  Report the largest support for a common threshold and common phase,
  and distinct returns possible allowing a different threshold and
  phase per anchor. These are deliberately optimistic support bounds.
  They cannot be used to tune a detector or claim independent trials.
