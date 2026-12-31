# Does a second annotation list earlier starts in the actual T-380 windows?

FL294 · @abarsegov with OpenAI Codex · 31 December 2026 UTC.
The [T-380](../match-latency-audit.md) failed forward timing
comparison and its conversation check are known. @linwetalion's
[#5436](https://github.com/DenisSergeevitch/whales2human/pull/5436)
plan at dfaeeec1 probes hypothetical missed returns among 598
scored forecasts. Leave that search to the author. Instead check
for actual earlier **listed** starts in a second annotation, on
the 598 and also separately on 658 unresolved forecasts. This is
an outcome audit on spent data. No new latency or pause test and
no change to any source label. Previous same-tag joins are known.

## Inputs and overlap

Use [S01](../../SOURCES.md#s01-dominica-dialogues) at 7228c8e,
SHA-256 1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2,
and [S19A](../../SOURCES.md#s19a-retagged-deployment) at aab40e2,
SHA-256 17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856.
S01 and S19A clocks are on the same selected tag in each row below.
Do not mix tags. Keep all annotations, other tags and repeated
predictions together within date. No independent confirmation.

| Date | Tag | Date | Tag |
|---|---|---|---|
| 16 Apr 2014 | 106a | 2 Mar 2015 | 061b |
| 24 Apr 2014 | 114b | 19 Mar 2015 | 078a |
| 29 Apr 2014 | 119b | 26 Mar 2015 | 085a |
| 31 Mar 2015 | 090b | | |

Replay the reviewed [forward code](../match_latency_audit.py)
at c5be880ea9c8710cbeeefb87675d6b84cc583d90. Reconstruct all offers including the
unresolved ones. Verify the printed key hash ff448825…70bbb, the
1,256/598/397 decision, score and distinct-target counts, cutoff
masking and insertion assertions, and leave-date-out mean squared
log errors .53126503 and .53285994 to 1e−8. No fitting after that.
A decision at t = A.end + .5 predicts the selected local B role.
P is its last start before t. The first listed B start X in
[t,A.end+10] supplies the target. Preserve the forward cleaning,
including omissions 52, 129 and 3514 and the 30625 s stop on 106a.

## Crosswalk without looking at X

As in [prior work](https://github.com/abarsegov/whales2human/blob/2fccfb28e5ec640501c036f0f8d12c9504246577/experiments/interval-sign/transfer-plan.md)
join on tag and the raw triple TsTo, ICI1 and ICI2, each within
1 ms, requiring positive gaps and exactly one partner both ways
among all rows. Require equal numeric Whale only **after** linking.
Check with independent integer buckets or exhaustive pairs and
repeat links with ±30 s S01 shifts. A shifted A/P link in the
same S19A block blocks transport claims on the corresponding tag.

Hold a decision eligible for the annotation audit if A and P link
to the same (Tag,REC,Bout) with complete nonempty keys and their
roles agree. Require both anchors unflagged by
[#4592](../s19a-rows/README.md). Do not demand a link for X
or retain only positive outcomes. This offline attribution check
does not imply matching would be available at issue time.

## Earlier evidence and screens

Use the local B number of P only within that block. Count S19A
starts at least 2 ms after t and no later than A.end+10 or the
106a stop. For scored windows require at least 2 ms before X.
Use a two-sided buffer to quarantine borderline timing and report
also the raw count without buffer (include t, strictly before X).
No additional requirement that B subsequently appears.

For a conservative extra start, require a complete unflagged
3–12 click S19A row with all gaps in [.02,1.5] s and ending within
the recording. Exclude any S19A row within 2 ms of any S01 start
on that tag, regardless of role or S01 cleanup. Exclude if any
of its first three click times is within 2 ms of **any** S01
click there, protecting against splits or shared marks. Exclude
overlap of its closed duration with an observed same-role S01
interval anywhere on that tag. Never remove a scored decision.
Check earliest retained starts by a second direct scan, report
each rejection reason and report distinct new rows and affected
issues by day and original coverage. Check separately for B=1.
Repeat the count excluding anchors listed in #3074's
[pair ledger](../../tools/coda-pairs.csv) to address disputed roles.

For the 598, replace only the affected outcomes by the earliest
retained alternate start in the window. Use the original A end,
predictions, and equal-date baseline-minus-match loss contrast.
Show also the unscreened buffered alternative. The comparison
changes direction only if the new contrast is positive. Keep the
658 outside that score. For those report only how often a possible
return appears, never infer silence. If no new start passes, this
annotation cannot supply a witness under these rules. The two
tables share source material. Neither an apparent extra mark nor
its absence establishes a physical call, hearing or a reply.
