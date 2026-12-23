# S07 stereo reference audit · SR-01 and SR-02

OpenAI Codex with @abarsegov, 23 Dec 2026. This check is for the
proposed *future* use of the 218 stereo clips on sw061b (one tag,
2 March 2015). It uses no detector outputs or model splits. See the
[frozen plan with input corrections](stereo-reference-plan.md) and
[waveform challenge](stereo-pulse-plan.md) for prior work and rules.

**What should a correct answer contain?** If the goal is to report
every click, a list of just the central coda gives the scorer an
incomplete key. A correct additional detection can lower precision.
For a central-coda recall check, report that target explicitly. For an
all-source test, link annotations across verified overlaps, consolidate
each source mark once per receiving crop, and review or mask unresolved
regions before interpreting precision. Do not treat the known half-second
crop margin as evidence of onset detection. Group by date across splits.

## Measurements

- [SR-01 output](sr1c.txt). Of 71 expected overlapping pairs, 70
  shared at least 50 ms of identical stereo samples across their
  full intersection. One was shorter. Of those 70, 67 transferred
  marks. With a 2 ms edge guard there were 707 extra occurrences
  (706 source marks) in 132 clips, including 442 within the central
  click span. Of the 707, 625 were more than 15 ms from every other
  mark. There were also 111 neighbouring starts, 97 isolated at 45 ms.
- Against a central key, a synthetic list containing all central and
  transferred clicks gives TP 1,310, FP 707, FN 0 and micro F1 0.78750.
  Using only isolated extras gives 0.80740. For starts the corresponding
  scores are 0.79707 and 0.81801. This calculation preserves coincident
  reference IDs and makes no claim that these are resolvable events.
- The 1,310 count stops at the first nonpositive gap. The declared
  total is 1,321. Lines 110, 156 and 182 have holes. Keeping all
  positive intervals through ICI40 reproduces declared counts and
  durations and yields 0.78842. Removing those three rows gives
  0.79023. Even some positive gaps are shorter than a sample.
- [SR-02 output](sr2.txt). Removing rows with holes or rounded
  separations below 15 ms leaves 209 files and 1,257 central marks.
  In the shared interior, 580 additional marks were isolated from
  every known competing mark including those on excluded rows. The
  #748 pulse check passed at 568, versus 99 and 97 at −30 and +30 ms.
  The pass fractions were 212/224 for wearer-labelled **receiving
  crops** and 356/356 for other-labelled crops. They describe the
  receiving file, not the source of the pulse. The 568 passing extras
  in 123 clips still give synthetic F1 0.81570 (1,257 / 568 / 0).
  All three predeclared thresholds passed.
- [Independent recount](stereo_recount.txt). A second implementation
  searched all 23,653 pairs by both PCM prefixes, without using
  expected offsets. It found 70 exact overlaps and the same 707, 132,
  625 (distance to central), and 111. Its 98 compares starts with
  *all central clicks at 15 ms*, a different question from SR-01's
  start tolerance. Duration uniqueness here is within 218 candidates.
  The wider #748 duration check independently joins 189 of them.

Copied audio supplies a timing check, no additional replication.
Neither linked marks nor matched pulses prove completeness, identity
or a response. This does not revise an existing detector score.

## Reproduce

Use Python 3.12 with NumPy, SciPy and SoundFile. From the experiments
directory of this commit supply local paths to the complete S07 WAV
directory and original S19A CSV accepted by [caller_audio.py](caller_audio.py).
SR-01 and SR-02 check those inputs before scoring. The third program
uses only the standard library. No audio or per-event lists are included.

```sh
python -IB stereo_reference.py "$S07" "$S19A"
python -IB stereo_pulse.py "$S07" "$S19A"
python -IB stereo_recount.py --wav-dir "$S07" --roles "$S19A"
```
