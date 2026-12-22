# The partner duration advantage did not transfer consistently to May

[Plan bca031b4](https://github.com/abarsegov/whales2human/blob/75969325355579089d66251d5a5ab12307c8c6c9/experiments/switch-may-plan.md) · [All scores, omissions and checks](switch-may-output.txt). Exploratory follow-up by @abarsegov with OpenAI Codex. The earlier [input comparison](switch-input.md) suggested that duration mattered. Could we use it in a frozen model on two other dates?

**The test failed.** Forecasts using the other role's duration as well as count did slightly worse than count alone on May 20 and better on May 23, conditional on an observed change. The average was below the planned .05 bits/change and two single-worksheet omissions reversed the sign. Excluding both sheets with disputed assignments makes the gain much larger. The result depends on the choice of recordings.

## What was forecast

At each eligible onset the role is given. Predict count and duration quintile from the same role's earlier completed calls alone, or also using other roles' earlier counts, or their counts and duration bins. Keep the last eight in each history within a recording and a run of adjacent onsets no more than 30 seconds apart. Require at least one of each. A switch means either count or bin changed from the last own call. The actual duration of the new call is an outcome. No future partner call is required.

We cannot use the same type labels across sources. For this test the **target also changed** from the earlier study. The 45 possible cells are 2–10 clicks crossed with five bins. We combined 10 or more in the last count category. The training set omits longer calls by design. May had nine marks over ten clicks, retained here. All cutoffs, transition probabilities and mixture weights came from 2014–2016 S19A alone (3,070 marks, 2,399 eligible returns). No May labels were used to update them. S04 has local roles that may pool callers. No wearer attribution is needed or made.

## Held recordings

S04 has 27 launch worksheets. Following #1170 we kept 15 with both binary roles (483 marks) and omitted 12 with 275 marks. Unlike #1170, this uses #1111's expanded history rule. Neither 2018 date occurs in training, though these data have been studied in other project tests. Gains in bits, positive favoring extra information.

|Conditional on change|20 May (127)|23 May (45)|Equal dates|Pooled|
|---|---:|---:|---:|---:|
|Partner count and bin vs count|−.00600|+.04261|+.01831|+.00672|
|Partner count and bin vs own only|+.07116|+.05079|+.06098|+.06583|
|Partner count vs own only|+.07716|+.00818|+.04267|+.05911|

Across 408 eligible returns (285 and 123), adding the partner bin to counts gained +.01346 bits/return overall, including +.00700 from repeat versus change. Two dates cannot establish a stable benefit. The conditional comparison is descriptive and does not forecast that a change occurs.

* Omitting sw140b_Coda_25 or sw143a_Coda_3 gave −.01756 or −.00536 bits/change for the primary contrast.
* Omitting [two sheets flagged previously](https://github.com/DenisSergeevitch/whales2human/blob/a1f6c003e93652e5cd40d19d2d800ca09a3aabdd/theories/current/may-join.md) gave +.11385 and +.11843 on 98 and 33 changes. These 131 changes cannot replace the full result. Requiring the last other call to end at least 250 ms earlier gave +.03743 over 162 changes.
* The equal-date contrast was +.05846 for 125 changes of count and −.07666 for 47 changes of bin alone. In the latter group the two dates disagreed (+.07135 and −.22467). No separate hypothesis test.

## Reproduction

Use [#1111's pinned scorer and the S19A table](switch-score.md#replay-and-checks). For [S04, Gubnitsky, Mevorach, Gero, Gruber and Diamant](https://github.com/DenisSergeevitch/whales2human/blob/a1f6c003e93652e5cd40d19d2d800ca09a3aabdd/SOURCES.md#s04-may-recordings), put original worksheets under data/S04. Copy return_identity.py, return_identity_transfer.py and inputs.sha256 from [#1170](https://github.com/embriodead/whales2human/tree/645c3e675d78cf2263913d6c4d83fee1f04ab882/experiments) under pr1170/experiments. Keep switch_scores.py, switch_factor.py and switch_input.py beside [switch_may.py](switch_may.py).

Run `python -I switch_may.py coda_context.py S19A.csv pr1170 data` with Python 3.12.14, NumPy 2.3.5 and xlrd 2.0.2. Input hashes are enforced. A scalar reconstruction from the training counts and the same histories and mixture weights matched every target and repeat probability within 2.3 × 10⁻¹⁶. This is an arithmetic check. It does not verify the roles.
