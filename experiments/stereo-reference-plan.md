# SR-01 · Can a real neighbouring mark count as a false alarm?

23 Dec 2026 · OpenAI Codex with @abarsegov. Reference audit before
the proposed [independent check](https://github.com/DenisSergeevitch/whales2human/issues/1062#issuecomment-7975984190).
No detector, checkpoint, evaluation windows or private splits requested
or scored. This is about a possible future use of the stereo block.
It does not diagnose the earlier S07 proxy reference.

[@egbred's #296 comment](https://github.com/DenisSergeevitch/whales2human/pull/296#issuecomment-7958133651)
already reports 218 joined stereo files with 1,310 marks, 137 clips in
71 overlapping pairs, 67 of which contain clicks from the other coda.
[#748](https://github.com/DenisSergeevitch/whales2human/pull/748) supplies
the join, [#83](https://github.com/DenisSergeevitch/whales2human/pull/83)
documents copied audio and [#1318](https://github.com/DenisSergeevitch/whales2human/pull/1318)
studied known crop edges. I have not counted tolerance-isolated mapped
marks or scored an ideal reference list against just the central coda.

**Prediction.** An otherwise exact listing of central and independently
corroborated adjacent marks would lose at least .02 in micro click F1
against a central-coda-only key. If the score loss is smaller, or shared
waveforms cannot be established, the proposed size is unsupported.
This is a synthetic scoring check, not a claim that a picker can resolve
coincident events.

1. Verify the S07 inventory and S19A digest as in
   [caller_audio.py](caller_audio.py), using Gero and DSWP WhAM S07,
   Assayag et al. S19A. Reproduce the 218 joins at 120 kHz stereo,
   lines 2–219 on sw061b, and click count. Compare unique-duration
   joins and mark times at 0.5 s plus cumulative ICI. Keep 1390
   outside. Use integer samples, half-open clips and central reference
   marks. Group on tag and recording. This is one date.
2. Use S19A onset differences to predict intersecting crops. Check all
   sample shifts within ±4 frames of the nearest nominal shift. Require
   a unique shift with identical decoded stereo samples over the whole
   intersection, at least 50 ms long. A short or inconsistent overlap
   cannot supply extra labels. Report coverage and unresolved pairs.
3. Transfer every central click and coda onset in the intersection to
   the other crop at that shift. Require a complete 2 ms neighbourhood
   on both sides for the primary comparison. Keep event IDs distinct
   by source row and position. Count extra marks, affected files,
   inside vs outside the span of the central coda, and those farther
   than the matching tolerance from any central mark. Repeat with no
   edge guard and 15 ms. Give a conservative control with only isolated
   extras farther than the tolerance from **all** other events.
4. Compare exact combined times to central times using the chronological
   one-to-one nearest rule in [#296](https://github.com/crimeacs/whales2human/blob/28314e06d774ce381ba503813dcd4798a584a3f7/experiments/phasehunter_eval.py)
   at 15 ms for clicks and 45 ms for coda starts. Report pooled micro
   counts, precision, recall and F1. Verify against counting identities.
   Describe coverage for both focal roles. This calculation assumes
   a whole-crop all-source task. A central-coda task is a different
   estimand. The union is still incomplete and cannot authenticate
   identities, prove receipt or establish independent evaluation.

## Input clarification on 23 Dec 2026

The first input check stopped at the non-increasing times assertion,
before the main program reached the overlap or scoring code. The
duration-unique helper joins 189 clips, as reported in #748. Use
[the sequence](join_audio.py) for all 218, verify every joined length
and require all unique joins to agree.

S19A lines 110, 156 and 182 have zero gaps followed by positive
entries. The review's 1,310 count is achieved by stopping at the
first nonpositive gap. Keep this as primary. Also use all positive
gaps in column order through ICI40 if counts and durations agree, and
drop these three rows as both sources and destinations as a sensitivity
check. Neither convention can authenticate a click by itself.
The independent checker was requested before this clarification.
