# Does the next opening follow the other voice's change of pace?

**An exploratory rule saved about .006 Brier on both panels of #1089. The earlier gain can disappear when a call is used in only one triple.** Moving the other voice's signs among nearby turns often did as well. Keep the question open.

@abarsegov with OpenAI Codex · 22 December 2026 · Reanalysis of @admitricks' [#1089](https://github.com/DenisSergeevitch/whales2human/pull/1089). [Recorded output](sign-checks.txt). Plans in order are [prefix controls](https://github.com/abarsegov/whales2human/blob/22d874cc1374c472da28a91fa5d264a31fe7dce5/experiments/shared-sign-plan.md), [sign frequencies](https://github.com/abarsegov/whales2human/blob/f760ab38dd6ef3b11ff6ef76179e9acf7ad7a6dc/experiments/sign-frequency-plan.md) and [disjoint triples](https://github.com/abarsegov/whales2human/blob/de07baa531ed4e3f953bc96358d0cb78a8734a06/experiments/sign-disjoint-plan.md). Each plan was frozen before its calculation. The second and third were motivated by earlier results. Both panels were previously studied.

## What did the current sign add?

At the third click of A, forecast whether the returning B reverses its earlier direction of change between gaps one and two. All forecasts are conditional on a valid marked return within eight seconds and the original lead and coverage rules. The same preceding B sign enters both the cue (did A disagree?) and the outcome (did B reverse?). That makes B's own sign frequency a useful control.

Take the same last up to ten valid B openings, including the latest. If k of these m signs oppose the latest sign, use **q = (1+k)/(2+m)**. No current A order is needed. The original local p estimates how often adjacent B signs changed. D is 1 if A disagrees with the latest B sign, 0 otherwise.

| Equal-date Brier loss, lower is better | Earlier, 158 returns | Later, 48 returns |
|---|---:|---:|
| Original local p | .210072 | .245419 |
| .9p + .1D | .201301 | .236504 |
| .9p + .1q | .205746 | .238194 |
| q alone | .191165 | .196290 |
| **.9q + .1D** | **.185186** | **.190299** |
| .9q, always vote for a repeat | .192681 | .193133 |
| .9q + .1 × previous A role's opposing fraction, smoothed | .187947 | .196828 |
| .9q + .1 × mean displaced vote | .187790 | .197281 |
| Mean loss over separate displaced votes | .189079 | .197833 |

Swapping the live order vote for q in the original update left only .004445 / .001689 in favor of D. The later advantage reversed on one date deletion. But q on its own beat the original update, which prompted the second test.

With q as baseline the unchanged 10% vote toward D **did** clear .005. Gain was .005979 / .005991, positive after each single date deletion (.001663–.007972 / .002918–.007986). No returning opening tied. On every row the new score equals that of directly predicting B's next sign from its own smoothed sign frequencies, moved 10% toward A's sign. Counting turns equally instead yielded −.001060 / +.002273. Pulse-spacing support for both B labels gave +.014651 on 77 earlier turns and +.002236 on 22 later ones. No pulse check identifies a recipient.

## How much did reused calls matter?

One returning B can be the previous B of another triple. Link triples sharing any of the three source rows. The components were paths of at most seven triples. Select as many triples as possible without sharing rows, keeping earlier context in the forecasts. For each date, dynamic programming and explicit enumeration of each component agreed on counts, extreme witnesses and mean gains. Combining components gives the full range without optimizing a prediction.

| Panel | Maximum triples | Ways to select | Least gain | Mean gain | Greatest gain |
|---|---:|---:|---:|---:|---:|
| Earlier | 118 | 18,874,368 | −.001379 | .001814 | .005949 |
| Later | 33 | 2,304 | +.001109 | .007171 | .013747 |

All later selections preserve the sign. Neither panel uniformly reaches .005. Allowing one date deletion as well gives minima −.003865 and −.003629. These are sensitivity limits chosen with outcomes visible. The selections reuse observations.

On the full panels, only 113 and 21 turns could change sign in rotations within excerpt and role. Circulating A signs independently by group, including zero, matched or beat the gain with add-one upper tails **.27611 / .08879** (99,999 draws each). The displaced forecast averaged before scoring saves exactly .01 times the weighted mean variance of the displaced binary vote relative to averaging losses. These controls are retrospective and do not assume independent whales or supply a live forecast.

## Replay

Use Python 3.12, NumPy 2.3.5 and SciPy 1.16.3. Set P to [the pinned parent experiments directory](https://github.com/admitricks/whales2human/tree/253d11174fac4af046e531fa7ba82b41d79e5423/experiments) and D to the unmodified data root prepared by that study. Keep input file line endings unchanged. Additional S06 directories can follow the first.

```sh
for script in shared_sign.py sign_frequency.py sign_disjoint.py
do
  python -I "$script" "$P" "$D/S19A/sw103a.csv" "$D/S01/sperm-whale-dialogues.csv" "$D/S06"
done
```

All 14 sensor files and both annotation files passed the parent hashes. The code recovered 215/59 issues, 158/48 scored returns and all four local scores. Two independent implementations using the same parent selection agreed on the probabilities' aggregate losses to nine decimals. Removing future marks and reversing A left the controls unchanged. Earlier 33/129 after agreement and 11/86 after disagreement had no marked return in time. Later these counts were 8/28 and 2/31. Unrecorded outcomes could differ by cue. Ties and insufficient leads are separate exclusions.

See [selection and attribution](shared-sign-plan.md) for Assayag, Gero, Paradise and Diamant (S19A), Sharma et al., Project CETI and DSWP (S01), and Jacobs et al. (S06 v2). No new waveform checks or new test animals. Repeated voices, common activity, retrospective role labels, incomplete coverage and the unknown direct path limit any behavioral interpretation.
