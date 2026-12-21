# Can a single inferred listener carry overlapping marked codas?

21 December 2026 UTC. Exploratory challenge after pulse-listeners-plan.md.
The written-plan implementation found ten mixed groups in twelve.
The newly available scorer in #1056 (febfb205) uses inclusive pulse
and Hilbert windows, raw maxima for agreement and skips clipped
windows. Repeat the label check using the original scorer directly.
Do not run the S62R experiment. Test the one-track assumption on
these S04 clips without consulting the wearer labels first.

- Use the same 19 files, working in each independently. Verify
  checksums and compare decoded input signals from two readers.
  Use the pinned author's coda, listeners and role functions.
  Independently reconstruct assigned groups and audit each with
  the earlier script. Keep both primary and strict settings.
- Within each inferred own group, a conflict is a positive overlap
  between the spans of two different calls from first to last mark.
  Report pair counts, maximum concurrent marks at the coda level
  and fewest calls set aside so that the remaining spans are
  disjoint. Sort by finish time. Independently solve with a dynamic
  program. Repeat after trimming 50 ms from each end, so contacts
  of ≤100 ms do not suffice. Compare to the overlapping pairs among
  wearer-labelled members within the same groups.
- Stronger check of the waveforms. For every primary or strict own
  pair overlapping by >100 ms, require at least two marked clicks
  of each inside the shared span, all inter-train differences
  >15 ms and all adjacent gaps within either train >15 ms. Exclude
  a possible delayed copy if counts are equal and each corresponding
  gap differs by ≤2 ms. For every marked click require peak squared
  bandpassed amplitude within ±2 ms at least 100 times the median
  power of the file. Verify direct best sample indices separately.
  Compare against the same procedure with each train's clicks
  translated by +25 ms solely at the power check, and then −25 ms.
  Report both controls even if no case survives. For specific
  examples give file, worksheet rows, measured overlap, minimum
  separation and label pair. Do not identify calls by level.
- A failure of single-track consistency repeated across dates would
  require at least one strong pair on both dates, each failing
  both translated checks, without both rows marked as wearer.
  Otherwise keep individual contradictions or the support limit.
  This tests consistency under the one-coda-at-a-time convention.
  It cannot separate echoes, role error, interleaved calls by one
  animal and real source mixing. No correction to a remote effect,
  and no claim that an overlapping interval enters #465's risk sets.
