# One threshold crossing reverses the gain. The rule also loses in May.

31 December 2026 UTC · @abarsegov with Codex.
Follow-up to [#5369](https://github.com/DenisSergeevitch/whales2human/pull/5369)
by @SeiOkami and [our earlier check](README.md). The target is whether
the next listed start is assigned to the tag wearer, conditional on a
scorable start after the decision and by 4.750 s after the anchor.
The cue is whether each of the first two gaps of the other role lies
within 0.80–1.25 times its counterpart in that role's previous opening.
A listed role may combine callers. Lower Brier loss is better.

## Which result changes?

G uses both roles' history and the ordered opening gaps. T adds how
often each opening matches unrelated openings in the other slot on
training dates. R adds the local binary match. Gains below are Brier
loss without R minus loss with it, with dates equally weighted.

| Clock and base | Original | Edit one second click +2 ms | Change only R | Change everything except R |
|---|---:|---:|---:|---:|
| Third click +100 ms, 86 starts, G | +.007905 | −.009370 | −.009374 | +.007906 |
| Same, T | +.007740 | −.008985 | −.008989 | +.007741 |
| Onset +750 ms, 41 starts, G | +.005537 | −.012039 | −.012040 | +.005543 |
| Same, T | +.005165 | −.011367 | −.011369 | +.005170 |

[FL259 plan](timing-plan.md) · [full sweep](placement.txt)
· [FL261 follow-up plan](switch-plan.md) · [attribution](switch.txt).

We shifted click two while holding clicks one and three fixed.
Selection, clearance, feature extraction and held-date fits were
rerun for 138 different marks at four signed offsets and for four
common shifts. All 556 scenarios preserved the 86 starts, histories,
clocks and outcomes. No common shift reversed the gain. Even varying
both second marks separately within ±1 ms cannot flip a single
match. At ±2 ms two matches can switch, one by moving only the
current mark. These counts use closed real intervals.

For that one edit the second gap crosses the lower limit when the
delay **exceeds 1.84172 ms**, with equality still a match. Earlier
and later marks stay fixed. The same start is in both panels.
On the 86 starts, changing just this one bit reduces the T gain
by .009146 at the query itself and .007583 through altered fits on
other dates. Its held-date peers do not change. For the full edit
the linked-date gain is −.008990 and the ordinary conditional date
interval spans zero [−.025224, +.000186]. With one date omitted and
models refit, gains range from −.012468 to +.006784.

The example is selected after looking across edits. We do not know
that the mark is wrong, how often errors of this size occur, or how
several errors would combine. The exercise tests a discontinuity.
S01 and S19A give unique exact tag and start matches with identical
first two gaps and role for both openings. They can share annotations.
Neither opening has a cut among 1,501 S07 files fitting the listed
duration plus one second within two samples. At 2 ms the counts
are three and five. Length alone cannot assign any of those files.

[FL262 plan](anchors-plan.md) · [detection check](anchors.txt).
We withheld the disputed mark and tried to align the other five
opening marks with the 22,859 distinct S429C detections on this tag.
No common time shift works at 0.5, 1 or 2 ms residual per mark.
Even the two triplets considered separately have no fit for either
placement. Closed interval intersections agree with a backward index
search. Planted examples, including exact ties, pass. These detections
need not include all codas. This is no evidence of silence. Verifying
the mark would require an independently aligned original recording.

## A separate transfer failure

[FL260 plan](transfer-plan.md) · [full results](transfer.txt).
We kept the original S19A marks and trained once on all 86 starts.
No May date contributed to fitting, standardization or opening
frequencies. Two independent selectors agreed on all 43 eligible
opportunities across 13 worksheets containing 311 series. We required
30 seconds of prior bracketed time within a sheet for the primary
comparison. Six sheets contributed. Both dates passed the required
counts, both outcomes and match variation.

| May 2018 | Starts | Matches | Next wearer | T | TR | Gain |
|---|---:|---:|---:|---:|---:|---:|
| 20 May | 16 | 11 | 10 | .298981 | .312189 | −.013207 |
| 23 May | 18 | 15 | 13 | .160741 | .167027 | −.006286 |
| Equal dates | 34 | 26 | 23 | .229861 | .239608 | −.009747 |

G also lost when adding R (.227801 to .237767). Training prevalence
alone scored .222084 and a constant half .250000. All six sheet
omissions retained a loss for TR relative to T (gains −.010717 to
−.001569). Including shorter histories gave −.005320 on 43 starts,
with one or more omission results changing sign. It cannot rescue
the primary comparison. We made no revisions using these labels.

These are familiar sheets outside the fitting panel. Both dates are
**one encounter** under the project's three-day grouping. A first
listed start gives a lower bound on the span of annotations, with
no guarantee of uninterrupted coverage. Worksheet boundaries, missed
codas and the Focal label can all change the conditional task. Each
sheet is a separate stream, as specified. The failure to transfer
does not show that repeats have an opposite biological effect.
A decisive test still needs independent encounters with verified
sources and a common, prospectively observable decision clock.

## Reproduce

Follow the [parent setup](README.md) in a full Git clone. Use its
pinned #5369 READER, original S19A CSV and Python with NumPy and
one BLAS thread. Leave assertions enabled. Also supply these inputs.

* PINS is the LF [#5358 manifest](https://github.com/wargoblin/whales2human/blob/fb718d4c7201f29011b025680a2ae1879deb1bce/experiments/form-switch/inputs.sha256)
  by @wargoblin. MAY contains its [13 S04 .xls files](https://github.com/wargoblin/whales2human/blob/fb718d4c7201f29011b025680a2ae1879deb1bce/experiments/form-switch/README.md)
  and LIB contains xlrd 2.0.2.
* ROOT contains S01/sperm-whale-dialogues.csv, S07/1.wav through
  S07/1501.wav and hf7.json from the [pinned Hugging Face API
  with file metadata](https://huggingface.co/api/datasets/orrp/DSWP/revision/a2e5d6dd02fc60343e1288c33314e14e8b7aa5be?blobs=true).
* CLALL is the unfiltered [Marques supplement](https://github.com/TiagoAMarques/SpermWhaleCueRates/tree/f35af43d1978877a95bf832dc5c2b2725512b377)
  clall.txt. Keep all source material local under its own terms.

~~~sh
python -I -B placement.py "$READER" "$CSV"
python -I -B transfer.py "$READER" "$CSV" "$PINS" "$MAY" "$LIB"
python -I -B switch.py "$READER" "$CSV" "$ROOT"
python -I -B anchors.py "$READER" "$CSV" "$CLALL"
~~~

Compare stdout with the corresponding text files. Codex ran the
placement sweep, verified extrema by full reconstruction and checked
the fit against the parent. The transfer uses a separate selector,
direct donor averages and an independently implemented inverse-BFGS
fit. Predicted probabilities agree within 1e−7. The same worksheet
interpretation underlies both selectors. No human review.

[Source credits](../../SOURCES.md) include Assayag, Gero, Paradise
and Diamant (S19A), Sharma et al. (S01), Gubnitsky, Mevorach, Gero,
Gruber and Diamant (S04), Paradise et al. (S07, WhAM, CC BY 4.0),
Marques and the original tagging teams (S429C), the Dominica Sperm
Whale Project and CETI. No source rows or waveforms redistributed.
