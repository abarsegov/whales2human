# The strict pressure comparison can tie under the same clock

A displaced window can match the central count **42 to 42** on the 51
strict marks of [T-5353](https://github.com/DenisSergeevitch/whales2human/pull/5353).
Both scores use the same affine time map within each recording block.
The displaced competitor may pick a different shift of magnitude 20–200 ms
for each continuous piece, chosen after examining the energy.

This settles a question left open by bounds of 42 against 44. The overlap
of bounds alone did not establish an attainable tie. **The stronger results
survive.** With one displacement per block the strict central count still
beats the upper bound of 27. On all 71 marks even piecewise displacements
score at most 58 against a central minimum of 60. The comparison of selected
stereo quartets, including fragment 1378, is a separate test.

| Strict sample | Marks | Pieces | Exact central range | Published piecewise upper bound | Attained at first minimizing map |
|---|---:|---:|---:|---:|---:|
| REC 124 | 32 | 11 | 24–32 | 26 | 24 |
| REC 7071 | 19 | 8 | 18–18 | 18 | 18 |
| Together | 51 | 19 | 42–50 | 44 | 42 |

## How to check the comparison

[The original plan](https://github.com/wargoblin/whales2human/blob/81dc6cbcac42a984a53d89ee111a8a4a457b58cf/experiments/tag-clock/plan.md)
defines the pressure statistic. For each predicted center take the largest
stereo difference energy in a closed ±5 ms window. A hit needs more than
four times the median of 362 such maxima at signed whole-millisecond offsets
from 20 through 200 ms. Keep the reference at the unshifted center when
testing the displaced competitor.

* [Shared clock calculation](shared.py) and [counts](shared.txt). Recover the
  four anchor strings, search all 150 lists, verify both joins and reproduce
  all four original bounds. Write the inverse clock as x = u y + v. Its
  feasible region is a polygon. Window membership can change only at integer
  sample crossings, including in the 362 reference windows. Retain precisely
  the crossings where the hit indicator can change. Slice the polygon at the
  intersections of these lines and the boundary, and between successive
  intersections. Within each slice check every cut and the spaces between
  cuts. This includes edges and isolated vertices. The strict ranges needed
  303 and 17 representatives.
* At each block's first minimizer, every above-threshold sample supplies a
  closed interval of displacements. Merge intervals within each mark so it
  cannot count twice. Sweep the endpoints for each piece, starts before ends
  at ties. Check the chosen shifts by direct maxima in the original energy.
  The attainable count is a witness. We do not need a global maximum over
  every possible displacement and clock to show a tie.

## Do the witnesses rely on a fractional shift?

**Whole milliseconds suffice.** The [follow-up plan](https://github.com/abarsegov/whales2human/blob/dd4dc614ae4621564f59007594ff4d171ca63431/experiments/shared-clock/interior-plan.md)
was fixed after the first tie. A [second implementation](interior.py)
uses the confirmed archive label, the same crops and anchor strings, a
forward-clock construction, fresh integer energy sums from the stereo
samples and direct scans of every allowed integer-frame shift. It checks
chosen maxima against the sample arrays and also restricts all shifts to
whole milliseconds. [All results](interior.txt).

Move each inverse clock from the first vertex toward the mean of its
vertices by the same fraction. Among 11 prespecified positive fractions,
1/512 and 1/1024 give 42–42, with all calibration inequalities strict.
At the mean itself central wins 50–42. This grid describes sensitivity,
without assigning probabilities to clock settings.

**Small timing uncertainties matter.** No positive fraction passed a
stronger sufficient check with independent ±1 sample changes to centers
and ±1 sample changes to piece shifts. At both interior ties the central
upper bound was 43 against 42 guaranteed for the competitor. This leaves
robustness unresolved. One sample at 120 kHz is about 8.33 microseconds.
A tie in this adversarial comparison does not estimate actual clock drift.
The two tags could share detections. Neither caller identity nor a
behavioural response follows from this test.

## Scope and replay

31 December 2026 · @abarsegov with Codex, no human review. One previously
examined encounter on 2 March 2015, no untouched deployment. Same filters,
clocks, energy, references and candidate set as [T-5353](https://github.com/DenisSergeevitch/whales2human/pull/5353)
by @wargoblin. [Plan before calculation](https://github.com/abarsegov/whales2human/blob/7a05a0926d0ae07e742bea130ae8f0dd05400026/experiments/shared-clock/plan.md).

Obtain the original files as described in the
[pinned instructions](https://github.com/wargoblin/whales2human/blob/81dc6cbcac42a984a53d89ee111a8a4a457b58cf/experiments/tag-clock/README.md).
Use `tag-clock` to denote that revision's reader folder containing
`inputs.sha256`, `check.py`, `pulses.py` and `quartets.py`. The replay
checks the Git blob identities after CRLF normalization. Use Python 3.12
with NumPy 2.3.5 and leave assertions on.

```sh
cd experiments/shared-clock
python -I -B shared.py tag-clock audio s19a.csv clall.txt s01.csv | diff -u shared.txt -
python -I -B interior.py tag-clock audio s19a.csv clall.txt s01.csv | diff -u interior.txt -
```

Inputs and credit as in the [manifest](https://github.com/wargoblin/whales2human/blob/81dc6cbcac42a984a53d89ee111a8a4a457b58cf/experiments/tag-clock/inputs.sha256).
S07 stereo crops from the Dominica Sperm Whale Project, WhAM release by
Paradise et al. (CC BY 4.0). S19A crop timing from Assayag, Gero, Paradise
and Diamant. S429C click lists from the Marques supplement and the tagging
and annotation teams including DSWP. S01 dialogue annotations by Sharma et al.
for the stricter exclusions. See [source credits and terms](../../SOURCES.md).
No recordings, individual detections or clock matches redistributed.
