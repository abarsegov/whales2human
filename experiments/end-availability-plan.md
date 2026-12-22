# Does waiting 300 ms reproduce the end label from earlier clicks?

22 December 2026 UTC · @abarsegov with Codex · 15d7b819.
Separate availability audit of [#1085](https://github.com/DenisSergeevitch/whales2human/pull/1085)
at [3cbd802f](https://github.com/lemonleks/whales2human/blob/3cbd802fa083c4b73970cbc290f36588f724a95b/experiments/coda_end.py). Its owner is testing associations with
starts. I know the published exposure counts and power exercise.
Do not score, shuffle or compare starts against non-starts.
Work on the pooled comparison rows, which are themselves selected
using observed event times. A row can reuse a coda many times.

## Sources and timing

Keep the exact code-pinned parent inputs, roles and clip cuts.
S19A retagged annotations and S01 as used by #465 and #548,
S04 May 2018 workbooks as used by #738. Use the original manifests
and record per-view sources, digest, marked interval, date, tag,
exclusions and reuse before comparisons. Treat simultaneous tags,
opposite roles and all views of a date together. All spent.
No holdout, independent replication or identity claims. See the
[source ledger](https://github.com/DenisSergeevitch/whales2human/blob/0e306f16ec5c70ca4774ebc88b8cc17bad700367/SOURCES.md).
No raw audio, cross-tag clock or propagation model. Times refer to
annotations on the same recorder. No reliable physical receipt or
notice bound. Role separation, missing or reflected marks, overlapping
voices, masking and filter delay remain unverified.

## Arithmetic check

1. Rebuild all parent rows and require its three risk counts, 3682
   cues and published (0.2,1.6] and (1.6,4] lag denominators. Use
   the parent's latest eligible cue only. Attach its marks from the
   source parser in stable order, verify identity by tag, start,
   end and count and keep complete-coda selection fixed. This
   gives the timer ideal segmentation, including knowing which
   beginnings to use. No claim to a live detector.
2. At t call A active if the latest mark observed on that cue
   is within d seconds, inclusive. Use only marks through t.
   Compare with the parent's last click plus d. Primary d = .300,
   secondary .150. Zero delay is a limiting diagnostic. Main band
   (0.2,1.6] s since onset. Require exact agreement to treat the two
   labels as interchangeable. Show changed rows by cohort and
   distinct affected cues. Also count release label changes in
   (1.6,6] using the parent's upper limit of d+2 after a mark.
3. Check that every early false end is inside an inter-click gap
   longer than d. Verify with an independent construction as the
   union of quiet intervals after each mark up to the next mark.
   For each cue compute the fraction of its duration more than
   d after the most recent click, before the last click, without
   weighting by listener events. Report both the number of cues
   at risk and the pooled duration fraction. Compare tied timestamps
   and exclude points within 1 ms of a click or threshold as a
   sensitivity check. Verify prefix invariance under deletion of
   later marks. No p-values or claim about the parent verdict.
