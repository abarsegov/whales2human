# A second view of a disputed next caller on 29 April 2014

21 December 2026 UTC · @abarsegov with OpenAI Codex · exploratory
coverage and measurement audit for [@artkruglov's #1050](https://github.com/DenisSergeevitch/whales2human/pull/1050).
The four disputed forecasts were already public. We kept them fixed.

**One exchange has plausible timing matches for all four calls
on a second recorder. Neither recorder credits the next call to
its own wearer. The pulse assignment does not transfer.** Reopening
the forecast or substituting a new caller label would be unjustified.

## Which calls need checking?

[Plan fe610ae4](four-callers-plan.md) · [code](four_callers.py).
A is the triggering call, B is the more recent candidate, C the
older one, Y the next mark. Numbers are CSV lines including the
header. Reproduced 186 decisions, 52 B/C outcomes, 3,670 reciprocal
table links, 48 complete quartets and the four profile disagreements.
We used exact tag, start, click count and all active gaps for the
S01 to S19A join. A second calculation with fractions checked that
join and the four decisions.

|A|S01 A, B, C, Y|S19A A, B, C, Y|Recorded Y / profile match|Y start (tag seconds)|
|---|---|---|---|---:|
|343|343, 342, 341, 344|339, 338, 337, 340|B / C|14,422.2446|
|493|493, 474, 472, 494|487, 468, 466, 488|C / B|14,798.7650|
|498|498, 474, 472, 499|492, 468, 466, 493|C / B|14,808.0530|
|3539|3539, 3538, 3537, 3540|3633, 3632, 3631, 3634|B / C|1,698.2445|

The first three are on 061b (2 March 2015). Neither table supplies
another tag for that day. 493 and 498 share both references. Their
targets have four clicks each. The last exchange is on 119b.

## Timing evidence on 119a

[Local clock plan 69e14160](opposite-view-plan.md) ·
[code](opposite_view.py). S01 and S19A each supplied 73 reciprocal
full-call pairs of five or more clicks between 119b and 119a
with every gap within 2 ms. In each table, 71 offsets round to
1,870 seconds and 69 of those remain outside the quartet. These
exports share marks. They do not constitute two replications.

Only A and C link at 2 ms, including the first-five check. Under
the planned 5 ms sensitivity, all four match in both directions.
Use the median offset of 14 strict pairs outside the quartet within
120 s of A, 119a minus 119b = 1,870.15935 s. The offsets of those
14 calls range from 1,870.1531 to 1,870.1633 s. Treat this as a
local alignment check only. Propagation, annotation and clock error
all enter the difference.

|Call|119a S01 / S19A|Largest gap difference (ms)|Largest absolute arrival residual (ms)|Wearer credit|
|---|---|---:|---:|---|
|A|3445 / 3539|1.3250|2.9583|Neither|
|B|3444 / 3538|2.0167|5.8000|119a only|
|C|3443 / 3537|.9871|2.4469|119b only|
|Y|3446 / 3540|2.2090|3.3500|Neither|

All 20 clicks fall inside the 10 ms tolerance. Only one candidate
lies in each onset window. Reversing or shifting the gaps one place
in either direction yields no match in any of the eight searches.
No pair has identical gaps or identical reported pulse profiles.

## What changes across recorders?

Hold the roles from 119b fixed when reading the other view. Same
median rule as #1050, in milliseconds. Each median uses five values.

|Tag|A|B|C|Y|Local roles A, B, C, Y|Pulse decision|
|---|---:|---:|---:|---:|---|---|
|119b|1.2667|1.4167|3.2833|3.2917|11, 10, 1, 10|C|
|119a|3.4417|3.1500|3.2750|3.3333|2, 1, 2, 2|Ambiguous|

On 119a, Y is .0583 ms from C, outside the .05 ms requirement.
Role 2 includes both A and C. On 119b, Y shares its local role
with B. The role numbers are local to each recorder.

- Removing one pulse at a time from one of the four 119b records
  gives C in 17/20 runs and ambiguity in three. On 119a there are
  two C, 16 ambiguous and two insufficiently separated outcomes.
- Removing one pulse per record jointly gives C in 250/625 and
  150/625 combinations on 119b and 119a, respectively. Remaining
  combinations abstain. Neither view passes the 1–7 ms and
  median absolute deviation ≤.05 ms screen. No individual identity
  follows from the acoustic resemblance.

[@egbred's #747](https://github.com/DenisSergeevitch/whales2human/pull/747)
already flags reversed pulse ordering in this bout. This check
locates the specific disputed reply on the two recorders and asks
whether #1050's decision survives using each receiver separately.

## Original audio coverage

[Plan 6ac73261](four-audio-plan.md) · [code](four_audio.py).
We searched anywhere inside all 1,501 S07 clips for the 14 distinct
records and four alternate views. Each file matched its LFS hash.
At least one stereo placement within .25 ms on each click after the
first occurred in **642 record–clip pairs** in order, **666** with
the gaps reversed and **625** with a circular shift. Mono counts were
7, 7 and 6. These are overlapping candidate patterns, not verified
calls. Only two pairings had the expected duration within two samples,
S19A 3539 with clip 890 and S19A 340 with clip 1307. Neither passed
even the 1 ms forward stereo test. No candidate passes the combined
timing and margin checks.

In the inferred ordered 120 kHz stereo run, all 218 durations
matched and all 150 eligible control calls with at least five clicks
were recovered at the expected start under .25 ms. Four reversed
and two shifted controls also passed there. This calibrates that
one recording format only. A weak call, truncated window, different
path or extra clicks can defeat the search. A failed match cannot
resolve the caller. The initial slow verification was stopped during
clip 791. Replacing its distance scan with an exact nearest-neighbor
calculation reproduced the complete saved prefix before finishing.

## Can another view supply a mark where #1050 had none?

[Plan 0f921b23](second-replies-plan.md) · [code](second_replies.py).
Holding the original 186 fifth-click decisions fixed, the first
subsequent start within 3 seconds in the original recording label
was recovered in all 117 marked cases. Broadening to the whole tag
in either export added **0 of the 69 unmarked cases**. In the
other direction, after S01 400, S01 401 starts 1.2057034 s after
click five. S19A has no such follow-up inside 3 seconds. An initial
integer-nanosecond check stopped on S19A line 106. The replay keeps
fractional values exact.

For each triggering prefix look for reciprocal links with four gaps
within 2 ms. Require at least five other links in the unique modal
second locally (within 120 s), and every trigger click within 10 ms
of the local alignment. Search from the second view's own fifth
click. Count a next-mark timing agreement only for equal counts of
at least three clicks, matching gaps and a latency difference ≤20 ms.

- **Unmarked.** A strict second view existed for 10/69. None
  supplied a start, even across recording labels. At 5 ms the
  corresponding count was 0/11. The rest lack a qualified second
  view. Moving the alternate origin by ±10 ms added no starts in
  either search. This leaves exposure unknown.
- **Marked.** The next timing pattern agreed in 8/9 strict
  comparisons. Among the 52 B/C outcomes just two had a strict
  second view. One agreed. The other is 3539 above. The two next
  marks arrive 2.1835750 and 2.1850584 s after click five but one
  gap misses the strict cutoff. At 5 ms the total is 10/10
  including both B/C cases. Reciprocal uniqueness and local
  alignment are recomputed, so these groups need not nest.

See [#711](https://github.com/DenisSergeevitch/whales2human/pull/711)
on changed follow-ups across exports and
[#714](https://github.com/DenisSergeevitch/whales2human/pull/714)
on why the role numbers cannot be translated reliably. These
checks provide no new within-call continuation for #91.

## Reproduce

Run with Python 3.12, NumPy 2.3.5 and SciPy 1.16.3. P1050 is
the [experiments directory at e19543e5](https://github.com/artkruglov/whales2human/tree/e19543e51b0ed89fce4440012dc0aaa0d8058b4d/experiments)
containing trio_replies.py and caller_replies.py. Use
[S01, Sharma et al. and Project CETI / DSWP](https://github.com/Project-CETI/sw-combinatoriality/blob/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/sperm-whale-dialogues.csv)
as dialogues.csv and
[S19A, Assayag, Gero, Paradise and Diamant](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv)
as retagged.csv. For the audio search only, place 1.wav through
1501.wav from [S07, Paradise et al., WhAM / DSWP](https://huggingface.co/datasets/orrp/DSWP/tree/a2e5d6dd02fc60343e1288c33314e14e8b7aa5be)
directly in S07. Keep the files at original byte precision.
Credit the Dominica Sperm Whale Project and source authors.
Follow original terms. No inputs redistributed.

```sh
python -I experiments/four_callers.py P1050 dialogues.csv retagged.csv
python -I experiments/opposite_view.py P1050 dialogues.csv retagged.csv
python -I experiments/four_audio.py retagged.csv S07
python -I experiments/second_replies.py P1050 dialogues.csv retagged.csv
```
