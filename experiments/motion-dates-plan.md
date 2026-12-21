# Why do the two prior movement summaries disagree?

Post-result diagnosis of 2defda9a. The window ending 12 s before the
wearer's coda improved the pooled three-way score but worsened its
equal-date counterpart. The more recent window worsened both. Two
concrete rivals are case selection and extrapolation. One day supplies
178 of 417 anchors. No new response endpoints, coefficients or cutpoints.

Use the exact intersection of complete sets for the two windows and
repeat the three-way H vs HM comparison with the same training and
weights. Compare observed scores (unseen restart by 4 s coded neither
as in 2defda9a). Report gains by date and pooled, including the date
with most anchors dropped first without changing fits, then removed
from both training and scoring. Give the number of positive dates.
If the pooled gain vanishes on the intersection, the one lost set can
change its sign. If it vanishes only after dropping the largest date's
scores, dependence on that date is sufficient to explain the pooled
direction. Distinguish a refit sign change.

Measure mass of held-out observations outside the training min-to-max
range on any motion feature in each fold. At prediction only clip each
motion feature to its training range, keep training unchanged, re-score
and repeat the summaries. If this restores a positive equally weighted
gain and a positive gain after omitting the largest day, describe the
loss as sensitive to extrapolation. Clipping is a diagnostic, with no
preference for the better score. Overlap of ranges cannot rule out joint
covariate shift. Confirm unaltered predictions on in-range cases,
date separation, equal roles, and agreement of the unmodified earlier
window's score with 2defda9a. This is descriptive, not a replication.
