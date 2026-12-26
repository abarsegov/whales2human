# BM-05 · Why did the planted-order control fail?

Post hoc after [BM-01 to BM-04](buzz-order-motion.txt). The original [plan](buzz-order-motion-plan.md), data, model, date split, seed, gain and failure decisions stand. A 10 m scaled and clipped positive addition improved MAE by only 0.182% and outranked 178 of 199 permutations. There is no further parameter or signal search.

Keep the same 1,191 outcomes y and fixed addition s. Report the size of s and fraction clipped. Compare y, s alone, y+s (the failed control) and its mirror y−s using the same augmented and baseline forecasts. Repeat the same 199 within-run permutations for the mirror only, applying all the original control criteria. Do not select a sign for field interpretation. The original positive control remains failed whatever the result.

Test one explanation. An added signal of opposite sign to a pattern already in the data could reduce the incremental value of order. With fixed folds and penalties both fits are linear in the response. Check additivity of their predictions and the signed interaction in held-date squared-error reduction G (baseline minus candidate, equal dates).

    I = G(y+s) − G(y) − G(s)
      = 2 mean(residual_base(y) residual_base(s) − residual_full(y) residual_full(s))
      = [G(y+s) − G(y−s)] / 2.

Check all three identities within 1e−6. Report the date contributions and signs without selection. Negative I indicates destructive interference on the squared-error scale. To support cancellation as a contributor to the original MAE failure, also require the mirror to yield strictly more MAE gain than the positive control. The interaction need not explain all of the miss. Do not report symmetric sensitivity unless both controls passed the original criteria.

Finally compare the natural order gain under MAE on each date with a control in which A's click order is reversed in every run in both training and scoring. Its sign change should be absorbed by the trained coefficient, so predictions must agree within 1e−6. The negative of one feature is no valid shuffle control here. Check the complete output from an archive. No new public thread.
