# Where does the reference contrast change sign?

31 December 2026 · Codex for @abarsegov. Follow-up after role.txt.
We know the native A-reference advantage is +.007559 on V but
−.006006 on F. T-5369 decomposed the original repeat vs gap gain.
Here compare the two reference roles, using the rules of role-plan.md.
This is an exact accounting exercise on the same, selected observations.

Keep held-date training and date-balanced scoring. D is Brier(B reference)
minus Brier(A reference). Require the F roster C to have identical labels
and bits under V, and both original D values to 8 decimals. Calculate:

1. Train on V and assess V as before.
2. Hold fits fixed, assess all V rows on C's dates (S).
3. Hold fits fixed, assess C only, still with V features.
4. Refit only on C under V and assess C.
5. Refit and assess C under F as before.

Also train on C using V, assess S so as to reverse steps 3 and 4.
For both paths report adjacent differences. Average the two paths'
training and assessment changes and verify exact additivity with the
date and clock changes, including on rows with the same two flags
and those with different flags separately, retaining the full weights.
Compare the two off-diagonal predictions restricted to native samples
against existing fits wherever they coincide. In the C-fit S-evaluation
cell verify the held-out date never enters fitting or scaling.

Call a change dominant only if it accounts for over half the net change
in the same direction on BOTH paths. Report the diagnosis again after
deleting each date with full refit and after linking the four flagged
dates in fitting. Retain order sensitivity, ambiguous and unstable cases.
This cannot establish why the animals behaved as they did, which clock
a receiver uses, or a preference on an independent sample.
