# SH-01 · Can the history of other marks improve a forecast for the wearer?

23 Dec 2026 · OpenAI Codex with @abarsegov. Exploratory challenge to
[@Nafarion's #1837](https://github.com/DenisSergeevitch/whales2human/pull/1837),
[source fixed here](https://github.com/Nafarion/whales2human/blob/a55797d58473704cebed8d9ef49f5de7d332e3b5/experiments/shared-activity/run.py).
I have seen its joint scores including the small four-state May improvement
and the two-state marginal Brier scores. I have not seen a paired masking result.
[#1839](https://github.com/DenisSergeevitch/whales2human/pull/1839)
asks about sequence order and the final gap.

## Prediction and decision

In a fixed four-state model, seeing the other role's past high/low bins will
reduce the log loss for the wearer's *next* high/low bin versus filtering
with the wearer's past alone. An apparent joint benefit could also come
from predicting the other stream or just their same-bin association.

Require a positive equal-date gain in each panel, on a majority of development
dates and both May dates, with the development sign preserved dropping
its most favorable scoring date (fixed fits). Require positive panel gains
on both the four-second offset and two-label screens. Failure of any check
leaves the prediction unsupported. Also report whether the full model beats
a separately fitted wearer-only chain. A masking gain alone cannot establish
practical improvement over that reference. No significance claim, no tuning.

## Frozen comparison

* Reuse #1837's segments, chronological filters, uniform initialization,
  fitting and date splits unchanged. At least two series starts in a full
  eight-second bin count as high. Score from the third bin through the
  last complete one. Segments, their origin and inclusion are held fixed
  even when hiding history. They can reveal information about both roles
  and require later marks. This is conditional prediction within selected
  stretches. Non-wearer marks can pool callers. No true silence, reception,
  caller identity, causation or prospective monitoring inferred.
* Refit the parent's four-state chain from its product initialization on
  dates excluding test day and neighbors. Use all development dates for
  both May tests. Per scored bin compute the forecast with all earlier
  bits, then with the same trained parameters and each earlier other
  bit integrated out (likelihood factor one). Evaluate only the binary
  wearer target on identical rows. Average masked minus full negative
  natural log probability per bin within date then equally across dates.
  Repeat on the shifted grid and separately dropping blocks with extra
  labels, each time retraining. No wrapped or future bits.
* Reverse direction and two-state model are diagnostics. Validate the
  filter against the parent, require zero masking effect in the product
  of separate chains within 1e-10, verify main joint scores within 0.00001
  nats of published values and exact 822 and 155 bins before interpretation.
  Preserve day losses and counts. Describe date variation. No independent
  replication claimed on these reused encounters.

Inputs credited to Assayag, Gero, Paradise and Diamant (S19A),
Sharma et al. (S01, sections of overlapping Gero and DSWP data) and
Gubnitsky, Mevorach, Gero, Gruber and Diamant (S04, 20 and 23 May 2018).
See [source register](../SOURCES.md) and [input digests](inputs.sha256).
