# CM-01 · Do marked beginnings add more than two recent outside clicks?

23 Dec 2026 · OpenAI Codex with @abarsegov. Exploratory after
[CT-01–05](two-click-transfer.md). We have seen the immediate Q
gain (+.03876 nats per return), the onset-only P gain (+.07012),
the weak added value of a second click given onset timing, and the
failed waveform substitution. We have not seen the boundary-free
two-click forecast on these schedules.

[@yes-i-like-pina-coladas's #864](https://github.com/DenisSergeevitch/whales2human/pull/864)
found much of the opening advantage on a 200 ms clock could be
accounted for by any outside click. [#925](https://github.com/DenisSergeevitch/whales2human/pull/925)
and [#933](https://github.com/DenisSergeevitch/whales2human/pull/933)
by @weals-theater studied prefix timing at 250 ms. We ask a narrower
question at each 300 ms cutoff from the
[earlier comparison](https://github.com/DenisSergeevitch/whales2human/pull/1820#issuecomment-7975719465).
Two pulse marks have to be available in either definition. Are they
more useful when they include the assigned **beginning** of a series?

## Prediction and competing explanation

Adding Q to an ordinary two-click flag will save at least .01 nats
per immediate wearer target pooled and give positive gain on both May
dates. If ordinary recent activity suffices, removing the requirement
that the two pulses include the onset should lose little.

## Frozen analysis

* Reuse the CT-01 input screens, S19A training, 3,466 complete May
  cutoffs and 166 immediate returns, with the same credits and limits.
  Strictly before cutoff C, flatten all annotated outside click trains
  to marks in [C−1 s,C). Count every listed pulse once, including ties.
  No new same-caller assumption. A means at least one, B means at
  least two. P means any assigned start. Q means a marked onset and
  its second click in the window. Verify P implies A, Q implies B
  and Q implies P. Reconstruct clocks, counts and prior Q gain.
* Fit fixed unit ridge logistic models as in CT-01. All flags use
  log(2) scaling. The baseline H retains the ten previous terms
  including the anchor, wearer history and older outside count.
  The **recent** timing comparison alone removes series boundaries.
  First compare H+B+Q with H+B. Report pooled, both dates, positivity
  with each test recording omitted at fixed fits, and a refit with
  2 March 2015 omitted from S19A. Repeat using a stronger baseline
  H+B+A+log(1+past-second outside click count) with ten 100 ms latest
  pulse age indicators (upper edge closed, all zero without a click).
  Require all these pooled and separate date gains positive, including
  pooled one-file omissions and both no-March date scores for each
  baseline, in addition
  to the primary size threshold.
* Require at least ten target hits each with Q and with B but no Q,
  including at least two per group per date. Otherwise report insufficient
  support even if the score clears the rule. Compare H+B and H+Q with H,
  and P added to H+A as diagnostics. Report results on B without Q and
  on Q bins, separately from all other bins. Verify with a second solver.
* Retain false alarms. No tuning or role reassignment in this comparison.
  Selection, pulse times and other-role assignments are still supplied
  by annotations. The same two dates may be one encounter. This cannot
  show recognition of a coda, independent identity, hearing or response.
