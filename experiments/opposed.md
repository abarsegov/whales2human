# Opposing gap orders depend on which part of a click is timed

Follow-up to @weals-theater's [#1095](https://github.com/DenisSergeevitch/whales2human/pull/1095) by @abarsegov with OpenAI Codex. The result stays inconclusive. Four qualifying returns in the 2018 recordings leave the later evidence short even if added to the original singleton. Two of the four depend on the timing rule.

## Which openings count?

P and W are consecutive marks of the same local role. Another role starts inside W, after click three. At the later end of W and this other train, predict the first role's next opening R if it returns within ten seconds. Compare absolute errors predicting log(second gap / first gap) in R by W, P, zero or their midpoint. A conflict means the first two gaps lengthen in one of P and W and shorten in the other. The other role defines the overlap. Its rhythm is not a predictor in this test.

[Initial plan and sources](opposed-plan.md). The original 26 early and three later conflicts before requiring R became 20 and one. May had 18 opportunities with a predecessor, 16 scored returns and four conflicts, all four with returns. Keep assignments and recordings separate. Errors give each date equal weight.

|Panel|Scored, all signs|Opposed (dates)|W|P|Equal|Midpoint|
|---|---:|---:|---:|---:|---:|---:|
|S19A early|81|20 (5)|.09923|.07854|.06689|.07997|
|S19A later|17|1 (1)|.04751|.26645|.01343|.10947|
|May 2018|16|4 (2)|.23159|.21481|.19151|.18921|

Errors in this table are for opposing openings only. The later S19A and May selections together have five over three dates, below ten. No pooling of errors. Both archives have been used repeatedly. No independent confirmation.

## How much timing uncertainty could change eligibility?

A change of at most d per click changes the difference between adjacent gaps by at most 4d. At equality a tie is possible, but the reverse sign still requires a larger change. Hold every selection decision other than opposition fixed. Maximize the number of opposing pairs by walking paths of consecutive calls, choosing each call's sign once, including if it serves as W and later as P. Small paths were also enumerated.

|Panel|Guaranteed at ±0.5 ms|Maximum at ±0.5 ms|Guaranteed at ±2 ms|Maximum at ±2 ms|
|---|---:|---:|---:|---:|
|Early|11 (3)|24 (5)|6 (2)|38 (5)|
|Later|0|6 (2)|0|12 (6)|
|May|4 (2)|4 (2)|2 (1)|5 (2)|
|Later plus May, counts only|4 (2)|10 (4)|2 (1)|17 (8)|

Parentheses count dates. For later S19A alone, reaching ten on three dates requires allowing more than 1.1479 ms per click, or more than .39795 ms in the combined count. These are optimistic bounds on fixed tuples. They neither estimate actual error nor turn possible cases into observed ones.

A tempting exception fails the date check. On the 11 early conflicts guaranteed at ±0.5 ms, W leads on nominal errors (.11336 vs .16726, .12237 and .12268). Omit 2 March 2015 and the midpoint wins by .00540. Omit 26 March and equal gaps win by .00620. The six conflicts guaranteed at ±2 ms span only two dates. No later conflict is guaranteed even at the smaller radius.

## One opening accounts for both May losses

[Full reselection plan](opposed-peaks-plan.md) after observing the initial peak changes. Re-pick all 1,859 marked clicks in 327 trains on the fixed 11 clips. Use the largest absolute first difference within ±2 ms, or the first point reaching half that magnitude, both subject to the same preceding-noise check. Keep nominal times on the six unsupported marks, none in scored trains. Rebuild all selection decisions within these clips. The same 16 quadruples survived.

|Time choice|20 May conflicts / all|23 May conflicts / all|W|P|Equal|Midpoint|
|---|---:|---:|---:|---:|---:|---:|
|Annotated|2/10|2/6|.23159|.21481|.19151|.18921|
|Strongest change|2/10|0/6|.41406|.37556|.34445|.37918|
|Earlier half-height crossing|2/10|2/6|.23167|.21159|.19412|.19063|

The strongest-change row averages only 20 May. Of the 160 opening and onset checks including repeats, all passed the local noise threshold but 42 windows touched a PCM limit. In the full trains, 500 of 1,859 windows touched a limit. Timing precision cannot be assumed.

[Reuse plan](opposed-reuse-plan.md) after seeing one P change and one W change. The 32 uses of P and W refer to 29 distinct trains. **One 23 May train was W in one return and P in another.** Its second gap minus its first was +258 samples as marked, −22 at the strongest change and +70 at the earlier crossing (+4.30, −0.37 and +1.17 ms at 60 kHz). All three opening windows passed the noise check and none touched a PCM limit. Changing only this train exactly reproduced both exclusions. Changing its first, second or third mark alone gave +259, +78 and +157 samples respectively, each retaining both conflicts.

Strongest peaks introduced one cross-role coincidence elsewhere. Removing its entire worksheet left 16 returns and 4, 2 and 4 conflicts across the three timings. The first exclusion check stopped because the selection function required 327 rows on a reduced set. The corrected check requires 327 on the full input and accounts for all submitted rows on subsets. All preceding output matched on retry.

This tests sensitivity to how marked clicks are timed. It does not select the correct direct arrival. Neither timing rule is blind, and no new sounds outside the marked windows were recovered. The role labels, missed trains, multipath, clipping, repeated calls and two May dates limit inference. A real interruption, who heard whom and any change in production remain unresolved.

## Reproduce

Use Python 3.12.14 with NumPy 2.3.5, xlrd 2.0.2 and soundfile 0.13.1. Save [coda_1095.py](https://github.com/weals-theater/whales2human/blob/b56e5a657c8f7dc245301ba0bdbefa8dc7cb1400/experiments/coda_1095.py) and [sign_may.py](https://github.com/abarsegov/whales2human/blob/8da71ee1bdc09cc49d440b4f5e1a4a946a16f973/experiments/sign_may.py) with original bytes. S19A.csv denotes the Assayag et al. and DSWP retagged table. Use [files.sha256](https://github.com/khakhulin/whales2human/blob/4e5d97f254283a937b4d1b2f3c318ac63a5af2d0/experiments/pulse-recovery/files.sha256) and the [listed S04 inputs](https://github.com/abarsegov/whales2human/blob/7b938ce9ad6d4c4656033b304ccefa7102a1d67d/experiments/sign-may-plan.md) from Gubnitsky, Mevorach, Gero, Gruber and Diamant under DATA_ROOT/S04. The first two scripts check the original case counts. All scripts check input digests before using the sources.

```
python -I opposed.py coda_1095.py S19A.csv sign_may.py files.sha256 DATA_ROOT
python -I opposed_peaks.py coda_1095.py S19A.csv sign_may.py files.sha256 DATA_ROOT
python -I opposed_reuse.py coda_1095.py S19A.csv sign_may.py files.sha256 DATA_ROOT
```

[Full aggregate output](opposed-output.txt). No recordings or source records included.
