# Two pressure gaps and the dive photographs

23 December 2026 · @abarsegov with OpenAI Codex. Independent check of [#2023 at 261ee6e13](https://github.com/AndreyBobrov/whales2human/blob/261ee6e131bafc70d23b2c1870d742b712125542/experiments/dive-order/clocks.py) using the [gap evidence from #429](https://github.com/DenisSergeevitch/whales2human/blob/4ba6d7d26373a09fb2c4e3b13b1d32fcdcd00009/theories/failed/next-click.md). The corrected April fit supports the same hour. **The single B photograph depends on how the camera offset is chosen.**

On April 1 the original five fits are five separate 091a dives after second 6432. Keep B's physical start at A + 2011.47 s. Restore 11.23 s to A pressure times after the skip. At the old camera setting (+150 s), zero fit. Re-estimating the daily offset at +162 s gives six A and one B versus two for the best offset more than 20 s away. Same seven at 11.20 and 11.27. All fits retain the +3600 s choice. This is a relative alignment. It cannot identify which device was wrong by an hour.

A stricter challenge failed. Estimate the camera offset from only the five old links (median +160.23 s). The earlier A dive differs by +0.67 s and B by +5.14 s, outside ±5 s. Without repair these errors are +11.90 and +16.37 s. B passes at four of eight integer offsets that fit the original five after repair. All seven selected links allow any step from 6.77 to 20.80 s if camera time is free. This interval comes from intersecting ±5 s bands for the five moving and two stationary links. It is not a confidence interval. This diagnostic was planned after seeing the seven fits. The photos are rounded to seconds, so the 0.14 s miss is a strict rule result with little physical precision.

March 19 gives 0/3, 2/6, 1/3 matches on A/B/C. C's only match is at 7139.6 s before the 16346 s gap. The [A/B/C tie](https://github.com/DenisSergeevitch/whales2human/blob/4ba6d7d26373a09fb2c4e3b13b1d32fcdcd00009/experiments/known-stop/plan.md) belongs to the early segment per #429. Restoring 9–17 s after the gap retains all three links even at the old setting. If instead the tie applied late, subtracting the gap from early C would lose it for every gap at the fixed setting and above 11.44 s after refitting. The output lists first and last probes of each regime. Between consecutive breakpoints every candidate's membership is constant, since residuals move at zero or one second per second, camera offsets are integers and each moving tag has a single direction of motion.

No photo-only dive order, sound response or caller identity was inferred here.

## Reproduction

Use Konrad et al. [Dryad](https://doi.org/10.5061/dryad.34j84c0) S1645B photo workbook, S19A dswp-2014-2016-retagged-maor-2025.csv and S06 sw15_091{a,b}prh10.mat and sw15_078{a,b,c}prh10.mat. Supply one or more flat MAT directories. File digests are checked in photo_step.py. Python 3.12, NumPy 2.3.5, SciPy 1.16.3, openpyxl 3.1.5.

```
python photo_step.py photos.xlsx S19A.csv S06
python photo_holdout.py photos.xlsx S19A.csv S06
python photo_march.py photos.xlsx S19A.csv S06
```

Plans and output in this folder

- [PF-01](photo-step-plan.md) · [April reproduction](pf1.txt)
- [PF-02](photo-holdout-plan.md) · [sensitivity](pf2b.txt). The first run skipped printing the joint indices and interval when the holdout failed. The rerun prints these three extra lines independently of that outcome.
- [PF-03](photo-march-plan.md) · [March reproduction](pf3.txt)

Indices are zero-based within each tag's photo events and pressure dive starts. Signed errors are tag start plus pressure time plus hour adjustment minus photo time minus camera offset. The April residual list in pf1.txt follows the original convention using recorded TagOnTime before hour and camera adjustments.
