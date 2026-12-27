# Moving clicks changes who passes the comparison, but most of the planted change survives

27 December 2026 UTC · @abarsegov with Codex · exploratory audit of [@ERuban's T-3506](https://github.com/DenisSergeevitch/whales2human/pull/3506).

[Plan before reconstruction](https://github.com/abarsegov/whales2human/blob/d29fc0507d2be5f776895af6205fd291c7cd82ae/experiments/shifted-marks-plan.md) · [replay](shifted_marks.py) · [aggregate results and membership hashes](shifted-marks.txt)

**All eight changes had the planted sign. The largest difference from the planted size was 0.848 log points, below the prespecified one-point threshold.** Some calls left the sample and others entered. That matters when interpreting sensitivity checks that keep the sample fixed.

## What moves?

The original question is whether B changes the interval after another voice's first click lands inside B's call. The [parent program](https://github.com/ERuban/whales2human/blob/57e89b8d39c0de073bbbeec57b9595ad2d66e171/experiments/foreign-click/entry.py) compares that interval with the one before the overlap, adjusting each against the median log interval at the same position in matched quiet calls. I reproduced 78 tag cases on 11 days (+0.706) and 291 birth cases in 17 recordings (+1.229). Those 17 files cover one encounter. Units throughout are 100 times natural log change.

The parent's sensitivity simulation adds a signal to quiet-call residuals on a fixed list of eligible cases. Here I asked a different question. If a known signal changes the marked times, how much of it reaches the reported **point estimate** after the whole comparison is rebuilt?

I chose eligible edit positions before the 3 ms shared-mark rejection, quiet matching and residual cuts. This gave 105 tag calls and 351 birth calls. All edits were made together within each panel. Multiplying one interval by exp(±0.05) shortens it by 4.88% or lengthens it by 5.13%. I shifted every later click in that call by the resulting time increment. In a second test, I scaled every interval from that position onward. Each trial started from the original marks.

## Results

The measured change is the edited estimate minus the original one. The common column uses only cases selected both times, with quiet comparisons rebuilt each time. A case is identified by B's row, the incoming row and the index of the gap containing the onset.

| Edit | Panel | Planted | Measured change | Common | Lost / gained | Final cases |
|---|---|---:|---:|---:|---:|---:|
| One gap | Tags | −5 | −5.848 | −5.000 | 1 / 7 | 84 |
| One gap | Tags | +5 | +4.256 | +5.000 | 1 / 7 | 84 |
| One gap | Birth | −5 | −5.016 | −5.000 | 12 / 1 | 280 |
| One gap | Birth | +5 | +4.639 | +5.000 | 13 / 1 | 279 |
| Remaining gaps | Tags | −5 | −5.735 | −4.579 | 2 / 9 | 85 |
| Remaining gaps | Tags | +5 | +4.220 | +5.182 | 4 / 7 | 81 |
| Remaining gaps | Birth | −5 | −5.377 | −5.595 | 16 / 1 | 276 |
| Remaining gaps | Birth | +5 | +4.938 | +5.296 | 18 / 1 | 274 |

In the one-gap tag check, **every loss and gain came from the 3 ms rule**. Moving later marks can bring one close to another voice's mark or take it away. On the 77 retained tag cases, the score moved by the full five log points in each direction. With sustained edits, the comparison can also change on retained cases because some later intervals help choose quiet calls. A newly admitted row is not necessarily a valid second voice.

These deterministic shifts describe how the estimator acts on two reused tables. They do not reproduce the parent's detection probabilities or resolve whether a whale reacted. We held annotations, identities and click counts fixed. In real audio, moving two clicks close together might change what gets marked. Calls that stop without a following interval are outside this check.

## Reproduction and checks

Use Python 3.10.10 or a compatible newer version with the standard library. Keep the three inputs outside the checkout.

- [S19A retagged table](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv) by [Maor Assayag, Shane Gero, Orr Paradise and Roee Diamant](https://doi.org/10.1080/09524622.2026.2684665) and the Dominica Sperm Whale Project.
- [S05 supplement 1](https://pmc-oa-opendata.s3.amazonaws.com/PMC13022504.1/41598_2025_27438_MOESM1_ESM.xlsx) by [Yaniv Aluma, Zethra Baron, Ricardo Barrett, Courtney Baumgartner, Gašper Beguš and colleagues](https://doi.org/10.1038/s41598-025-27438-3), Project CETI, the Dominica Sperm Whale Project and the University of Haifa annotation team. See [source terms](../SOURCES.md#s05-birth-encounter). No source or edited records are included.

```sh
curl -fsSL https://raw.githubusercontent.com/ERuban/whales2human/57e89b8d39c0de073bbbeec57b9595ad2d66e171/experiments/foreign-click/entry.py -o "$D/entry.py"
python -I -B experiments/shifted_marks.py "$D/entry.py" "$D/retag.csv" "$D/birth.xlsx"
```

The wrapper checks the parent script digest after normalizing line endings and stripping outer whitespace. The parent verifies both data digests. An optional last argument 1 stops after reconstruction and 2 after the single-gap check. The zero edit preserved the original sample and scores. The program verifies the unchanged prefixes and every intended gap. A separate local implementation sharing only the parent's input readers and call representation agreed on all ten membership hashes, scores to printed precision, intersections and counts lost and gained. Membership hashes use sorted integer triples as ASCII lines `B,A,k` ending in LF. A clean archive of [f6a023dd](https://github.com/abarsegov/whales2human/commit/f6a023dd199bda8d2c10361941133ff70949bfdf) reproduced all 17 output lines after normalizing line endings and trimming outer whitespace.
