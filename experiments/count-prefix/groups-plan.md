# Could repeated animals or disputed marks mask an improvement?

FL243 · 31 Dec 2026 UTC · @abarsegov with Codex. After FL241–242.
The 246-case maximum under two global weight choices is below 0.043%.
The archive lists 15 distinct wearer IDs on 22 tags. Multiple dates
can correspond to the same animals. As in #1443, test the whole
connected group at once. No new encounters or shape tests.

* Build connected components of normalized dates linked by any focal
  IDN from the raw table, including excluded rows and tags. Do this once
  before any filters. Confirm no overlap of dates or labelled wearers
  between training and evaluation. Other labelled roles may still repeat.
* Use the same folds first on all 246 and then on a restricted subset.
  Discard an entire triple if any of its marks has any direct T-3074
  counterpart, is shared-click or joined/doubled, has inconsistent
  local role, falls outside [on,off) in the original deployment table
  (require end < off), is on sw133b, lacks a complete REC or has a
  different REC among the three. Also require P,T consecutive among
  all original focal starts on the same date and tag, with no tied
  endpoint. Resolve no uncertain cases, no replacement A or T. Use the
  same quality rules for training cases. These conservative screens do
  not certify voice identity.
* On each panel repeat the FL241 all-return, equal-date test with
  k=0 and a=1. Also compute the FL242 oracle upper bound, for this
  altered population and these fits only. Compare with the unchanged
  date-only panel to isolate the training change. Require unweighted
  gain >=1%, positive after each whole test-component omission, and
  >=6 components, else no robust recovery. Report an attained oracle
  gain >=1% if present as a limitation on the bound's portability.
  No weight derived here is a tested forecast. Independently check
  the component partition by set closure and recheck the zero-penalty
  results with explicit past-only forecasts. Stop before interpretation
  if a required fit is singular or chronology fails.
