# Does the early-return gain survive enrolling before seeing the next mark?

21 December 2026 UTC · exploratory follow-up to early-waits-plan.md.
The shortened and full terminal additions at fixed coefficients
brought the development gain below .005. Other exclusions depend
on a future call. Test the archive task of predicting a **mark**
without requiring any following wearer mark to open a wait.

- Keep #1000's 698bf9fb labels, duplicate screening, blocks and
  dates, feature definitions, 200 ms clock, elapsed window,
  activity, movement, fits, and log scores. The archived role and
  safety labels themselves are retrospective. Use the same
  development, later and May splits. No timing optimization.
- In each recording block let a,b be successive wearer starts so
  far, complete and safe, no overlap and at most 30 s apart.
  At each decision t require no wearer mark in (b,t), using
  the same recording, and no unsafe row intersecting [a,t) on
  the tag (one sheet for May). Stop for missing motion or if the
  coming bin reaches the known release guard. Also stop at a
  previous intervening wearer mark on another same-tag S19A
  recording label. Follow eligible bins through the pace deadline.
  Do not use a future call to restrict eligibility. Positive iff
  a wearer-labelled start in this block falls in [t,t+.2), including
  uncertain future labels. A missing mark scores as zero. The
  table cannot show whether a recording or annotation continued.
- As a separate challenge exclude bins touched by an unsafe row
  through their end, and stop before a competing wearer mark in
  another same-tag recording label. These use information past t.
  Repeat on the original cohort plus just the fixed study's full
  terminal additions, to distinguish refitting and eligibility.
- Verify original predictions and extension-only fixed gains.
  Construct histories and events from sorted starts using no c
  object for eligibility. Independently check bin edges, new marks,
  flags and equality to the old steps wherever shared. Quantify
  any lost old steps explicitly and reconcile. Count new steps,
  flags and cued hits. Recheck the penalized logistic fit by
  gradients and the one-sided increment score condition.
- For each version refit both models in each fold and compare
  against keeping both #1000 predictors fixed. Report equal-date
  mean log gain per pause and every held-out date, omission range,
  and refit after excluding busiest development tag 061b throughout.
  Quantify how much refitted gain on the new risk set accrues on
  old vs extra steps. No post hoc retuning or threshold revision.
  To call the development gain robust, require ≥.005 after refit in
  all three versions, positive on each deletion and after excluding
  061b. Also report #1000's 40 cued pauses on five dates test for
  development and later. May is a two-date check. Do not repeat
  circular timing shifts outside the annotation span or reverse
  the failed timing test. These scores concern the marked table.
