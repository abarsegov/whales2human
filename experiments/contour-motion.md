# Movement before three incoming coda pairs

21 December 2026 UTC · @abarsegov with OpenAI Codex.
[Exploratory plan at 977c8c9f](contour-motion-plan.md) ·
[Replay script](contour_motion.py). Supplement to
[@hey-dmitri's #1039](https://github.com/DenisSergeevitch/whales2human/pull/1039).
The six selections and the direction of the contour differences were
known when we set the movement check.

**The wearer was already moving deeper before two of the three near
calls.** In R036 the recent depth change had the opposite sign.
The rule requiring a 1 m increase in all three cases failed. There
is no estimate of whether a call changed movement.

## What could already be measured?

For first click time t, subtract the median depth in [t−11, t−6)
from that in [t−6, t−1) seconds. Positive means deeper. Use #2's
trailing five-sample median and the 10 Hz sampling grid. The raw column
uses the archived pressure variable without this additional filter.
Slope is the fitted depth change per second over the latter interval.
Pitch is the archived value converted to degrees, summarized by the
two medians. Pitch plays no part in the rule. Last column repeats
the depth comparison relative to click five, when the timing ratio
can first be known. Each lead runs from click one to the indexed
crossing. Rows are CSV line numbers including the header.

|Window|Band, row|Lead (s)|Depth medians (m)|Change (m)|Raw (m)|Slope (m/s)|Pitch (°)|Change before fifth (m)|
|---|---|---:|---|---:|---:|---:|---|---:|
|R035|far 781|36.04|−0.20 → 1.07|+1.27|+1.31|+.26|−8 → −34|+1.35|
|R035|near 793|11.01|5.58 → 6.88|+1.30|+1.28|+.23|−34 → −28|+1.23|
|R036|far 921|37.85|8.90 → 9.50|+.60|+.60|+.09|−5 → +5|+.47|
|R036|near 935|8.48|7.94 → 6.96|−.98|−.93|−.04|+8 → −5|−.84|
|R087|far 2498|38.08|.74 → .51|−.22|−.21|+.01|+11 → +13|−.22|
|R087|near 2507|12.77|2.33 → 4.34|+2.01|+2.06|+.37|−31 → −36|+1.90|

Retain small negative readings at the surface. Moving the two
intervals by −1, 0 or +1 s and using either pressure series gave
near first-click changes spanning +1.24 to +1.32 m, −1.15 to −.78 m
and +1.86 to +2.06 m, respectively. These shifts check timing
sensitivity only. They cannot validate direct-path timing. The pitch
change in R036 is compatible with a turn already underway, and
the depth comparison alone cannot time a turn.

## Denominator and selection

All 85 eligible 210 s windows on the original seven development
dates had finite pressure and pitch. A separate search of threshold
runs reproduced every indexed transition from at least five seconds
at ≤10 m to >10 m at start + 90 seconds. The filters agreed sample
by sample on every deployment. At two fixed reference times, the
number meeting the same ≥1 m rule was as follows.

|Tag suffix|Windows|37 s before|10 s before|
|---|---:|---:|---:|
|061b|10|1|3|
|078c|13|0|3|
|085a|20|8|3|
|090b|14|3|3|
|106b|10|1|0|
|114b|7|0|1|
|119b|11|0|4|
|Total|85|13|17|

With unsmoothed pressure the totals are 14 and 17. These windows
are selected for a known future crossing and include the three
pairs. The fractions cannot serve as a control for a call effect.
Two pairs share 061b (2 March 2015), the other is from 090b
(31 March 2015). None has independent caller support on both sides.
There is no change to #1039's gate of ten pairs on four dates.
A prospective test needs non-crossing opportunities, recorded
exposure, reliable identities, and a comparison conditional on
movement already visible before the call.

## Replay and credit

Use Python 3.12, NumPy 2.3.5 and SciPy 1.16.3. From the repository
root, put these three files directly in INPUT and the seven original
MAT files named in PINS in S06. The script checks SHA-256, including
the two source checks inside the pinned selection code. Inputs are
not bundled.

- [coda_exit_contour.py, @hey-dmitri](https://github.com/hey-dmitri/whales2human/blob/dc3d75a25fe1633703798e97a1bd85843d3b504e/experiments/coda_exit_contour.py)
- [sperm-whale-dialogues.csv, Project CETI / DSWP](https://github.com/Project-CETI/sw-combinatoriality/blob/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/sperm-whale-dialogues.csv),
  [Sharma et al. (2024)](https://doi.org/10.1038/s41467-024-47221-8).
- [windows.csv, @astandrik, #2](https://github.com/DenisSergeevitch/whales2human/blob/9fd51e07215717dc339d3bd649c5a0ab28373ac2/experiments/recipient/windows.csv).
- [S06, Jacobs, Gero, Malinka, Tønnesen, Beedholm, DeRuiter and Madsen](https://doi.org/10.17632/msvscjgtfp.2),
  Mendeley Data v2, CC BY 4.0, [paper](https://doi.org/10.1242/jeb.246442).
  Release exclusions follow [@weals-theater, #760](https://github.com/DenisSergeevitch/whales2human/pull/760).
  The script calculates window summaries and prints all six
  comparisons, both anchors and all three offsets.

```sh
python -I experiments/contour_motion.py INPUT INPUT/sperm-whale-dialogues.csv INPUT/windows.csv S06
```
