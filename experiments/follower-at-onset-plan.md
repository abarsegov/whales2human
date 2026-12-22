# What do we lose by waiting for the third click?

22 December 2026 UTC · @abarsegov with Codex · ea75c386.
[#1086](https://github.com/DenisSergeevitch/whales2human/pull/1086)
finds that the previous follower F correctly anticipates 111 of 144
eligible next labels, versus 83 for recency. Only three choices on
other dates. The original switch rule lost. Of 2,462 development
anchors, an early start disqualified 466 before checking whether
the prior history sufficed. Do such exclusions create the apparent
advantage of F? This question concerns marked turn order. It cannot
tell whether a whale could recognize the labels or who answered.

## Original and earlier decisions

Reproduce the roster at
[0503b595](https://github.com/rtalyutin/whales2human/blob/0503b59569d1395868acc9fa8f6f535b46076898/experiments/returning_partner.py).
Use the same [S19A release](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv)
and [date groups](https://github.com/rtalyutin/whales2human/blob/0503b59569d1395868acc9fa8f6f535b46076898/experiments/returning-partner-plan.md).
One recorder per date, same seven development and seven replay
dates, no fitting. Bind all segments per day. Other recordings,
S01 duplicates, repeated units or individuals cannot supply independent
replication. Audit digest, intervals and views. Credit DSWP, Assayag,
Gero, Paradise and Diamant. Prior work includes #278, #111, #668 and
#1050. All dates previously inspected. This is exploratory.

At A's **first** annotated click, allow no later input. Use the last
30 s within Tag/REC/Bout with the original tie rule through that instant.
Take the two most recently heard distinct other labels. Find X, A's
previous onset in that history. Require X's two valid opening gaps
and the prior follower F as in #1086. The next onset after X must
be a candidate appearing 100 ms to 4 s after X's third click and
strictly before A. This guarantees X's third click is in the past.
Do not examine A's gaps or require another opening mark for enrollment.
Compare F with the most recent other role and with the #1086 order
heuristic (recent for one intervening mark, older for more).

## Target and falsification

Count a hit only when the very next marked start is unique and belongs
to the predicted role, 100 ms–4 s after issue. Never skip a competing
start. Include every issued forecast in yield. A missing timely mark
is unscored for accuracy and never a claim of silence. Show the counts
for both candidates, other outcomes and missing coverage, separately
for the following stages.

1. All first-click forecasts and target timed from onset.
2. Keep original valid openings and remove starts through A's third
   click. Use the **same onset-based target** to isolate selection.
   Show those dropped separately by reason.
3. On the retained roster re-anchor the target to the third click.
   Require exact agreement with all source choices and exclusions.
   Attribute the change in net hits (F minus recency) to exclusion
   and retiming, keeping the original number issued as denominator.
   Also give yield per surviving decision. Compare a timer using the
   previous opening duration (X's two gaps) with no test of A's gaps,
   abstaining if an onset intervenes through the timer. This tests
   whether elapsed time alone imposes similar selection.

Expect the selected sample to show at least five percentage points
more F advantage over recency in yield per surviving decision than
the onset roster, **before** retiming. Require positive selection
change after each date omission, on equal-weight common dates, on
row-disjoint decisions and on replay. A material advantage at onset
itself requires F to beat both alternatives on equal dates and in
pooled yield, survive each date omission and transfer to replay.
Each panel requires at least ten additional unique candidate outcomes
removed before the original decision across at least two dates to
interpret selection, and ten disagreements with each comparator over
at least two dates to interpret a predictive advantage. Otherwise
leave that claim unresolved. Do not combine panels for a verdict.

Use the original chronological order to greedily retain disjoint
decisions, never reusing an anchor, prior sender, candidate, prior
follower or next mark. Recheck with a 300 ms lower target limit,
after removing the flagged recording tails, and excluding March 2.
Test future perturbation and truncate later material. Local roles,
episode membership and the existence of the marked coda itself are
assigned retrospectively. No tag motion, cross-tag synchronization,
call path, reception, movement or independent caller claim.
