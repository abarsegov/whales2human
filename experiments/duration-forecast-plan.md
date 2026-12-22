# 84b1943d · Does an extra click after the usual duration predict another voice starting soon?

Exploratory follow-up to [eb0f6c9d](duration-entry-plan.md). Only 14 of 342 first entries into long A calls came after a click past the prior median, seven after that age plus 200 ms. That analysis selected on a later event. Now include decisions without overlap. Same S01 table, 182 recording views, parent version, credits and clock limitations. No new recordings.

## Fixed forecast

Each unique start of local role A sets a clock. Exponentiate the median log of all positive earlier A durations ending strictly before this start within REC, minimum three. No whole-recording role count requirement. Issue at A start plus that duration plus 200 ms, provided no subsequent annotated start by any role through this time. Keep A even if its size is unknown and include earlier overlapping trains. X=1 if a click of this A train occurred strictly after the median age and by issue. Reconstruct the prefix from positive gaps without using final duration. Verify by truncating at issue. Earlier completed-call membership is an annotation assumption.

Predict a new annotated start by **any other role in the next 500 ms** even if A ends, another A starts or several roles join. Use the same window for both X values. No record after the observed segment counts as no recorded start in the primary annotation task. Silence remains unknown. Report attrition, positives, overlaps and follow-up by X. No attribution to named animals, live recognition or perception.

## Models and challenges

Hold out each date. Standardize logistic regression inputs on training targets, minimize summed log loss plus five times the sum of squared slopes, intercept unpenalized. H includes log prior median, log last completed A duration, log(1 + seconds since last A and other start, cap 30 s, missing as 30), A and other start counts in 5 and 30 s before A, whether any prior other onset occurred and whether A has label 1. P adds A click count through the median and presence of a click in the 200 ms up to that age. Compare P+X to P, H and H+X.

Average Brier loss within date then equally over dates with ≥10 decisions. Report pooled results, log loss, date omissions, fitted X direction and 95% intervals by 10,000 date resamples, seed 8419. Require ≥6 dates with ≥5 decisions of each cue and ≥20 positives per cue overall. Credit X as predicting a quicker start only for ≥.002 Brier gain over P with positive lower interval, ≥70% dates improving, positive after every deletion, same log loss direction, positive X slope in every fold and gain over H.

Compare to averaging forecasts over all rotations of X within REC and A role at fixed fits, including identity. Require >50% of targets movable in varied groups and gain over that retrospective control. Also require a positive Brier gain with later recording evidence, using opportunities whose REC has another annotated click at or after the horizon. Show extreme gains if every apparent zero without such evidence can instead be a positive, with predictions and date weights fixed. This checks only right-boundary uncertainty. Report sensitivity excluding calls with another role active at A onset. Repeated windows, local activity, incomplete annotations, shared animals and propagation remain concerns.
